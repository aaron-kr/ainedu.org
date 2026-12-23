"""Pre-archive clean-up: shrink a semester folder before keeping it for years.

Three steps, each run by hand:

  1. scan     Walk a folder, write an editable plan file, print totals per class.
  2. apply    Carry out the plan (after you have read and edited it).
  3. archive  ZIP each class folder separately (each with an ARCHIVE-README.md),
              copy loose top-level files, write ARCHIVE-SUMMARY.md and checksums.
  (summarize does the last part for ZIPs that already exist.)

    python pre_archive_cleanup.py scan    "D:/Teaching/Spring-2026"
    python pre_archive_cleanup.py apply   "D:/Teaching/Spring-2026" plan.txt [--yes]
    python pre_archive_cleanup.py archive "D:/Teaching/Spring-2026" --dest "E:/Archive" [--whole] [--only "Class A"]

The screen shows totals per class folder and category only, never a student's
path, so it is safe to run inside an AI session. The plan file lists full paths:
open it yourself.

Plan file format, one action per line, tab separated, path relative to the root:

    DELETE   <path>      remove a file or a whole folder
    SHRINK   <path>      resize an image to --max-edge pixels, same name and format
    TOJPG    <path>      resize and save as .jpg, then remove the original
    GITLOG   <path>      write the repo's commit history to GIT_HISTORY.txt, then
                         remove its .git folder (keeps dates and messages, drops
                         old file versions). Offered commented out: your choice.
    # ...                skipped: delete a line to keep the item, uncomment to add it

Nothing is changed by `scan`. `apply` without --yes only prints what it would do.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import random
import shutil
import stat
import sys
import time
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# ---- run statistics (the same block in every ainedu tool) -------------------
# Each run adds one line (tool, date, seconds, counts; never names) to a stats file:
# $AINEDU_STATS, else the nearest _tool_stats.jsonl in the data folder or above it,
# else ainedu-private/run_stats.jsonl. Set AINEDU_STATS=off to turn it off.
import os as _os, time as _time, json as _json, datetime as _dt
from pathlib import Path as _Path
_T0 = _time.time()
def record_run(tool, near=None, **counts):
    where = _os.environ.get("AINEDU_STATS", "")
    if where.lower() == "off":
        return None
    path = _Path(where) if where else None
    try:
        near = str(near) if near else None
    except Exception:
        near = None
    if path is None and near:
        for d in [_Path(near).resolve(), *_Path(near).resolve().parents]:
            if (d / "_tool_stats.jsonl").exists():
                path = d / "_tool_stats.jsonl"; break
    if path is None:
        path = _Path(_os.environ.get("AINEDU_PRIVATE", _Path.home() / "ainedu-private")) / "run_stats.jsonl"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        line = {"tool": tool, "when": _dt.datetime.now().isoformat(timespec="seconds"),
                "seconds": round(_time.time() - _T0, 1), "folder": _Path(near).name if near else "", **counts}
        with open(path, "a", encoding="utf-8") as f:
            f.write(_json.dumps(line, ensure_ascii=False) + "\n")
        return path
    except OSError:
        return None
# -----------------------------------------------------------------------------

# ---------------------------------------------------------------- rules ----

# Folders that are always regenerable (package installs, caches, IDE state).
JUNK_DIRS = {
    "node_modules": "node_modules",
    "bower_components": "node_modules",
    "__pycache__": "python-cache",
    ".ipynb_checkpoints": "python-cache",
    ".pytest_cache": "python-cache",
    ".mypy_cache": "python-cache",
    ".ruff_cache": "python-cache",
    ".tox": "python-cache",
    ".next": "web-build-cache",
    ".nuxt": "web-build-cache",
    ".parcel-cache": "web-build-cache",
    ".turbo": "web-build-cache",
    ".svelte-kit": "web-build-cache",
    ".angular": "web-build-cache",
    ".sass-cache": "web-build-cache",
    ".jekyll-cache": "web-build-cache",
    ".gradle": "ide-cache",
    ".vs": "ide-cache",            # Visual Studio: holds the large .VC.db / ipch files
    "ipch": "ide-cache",
    ".idea": "ide-cache",
}
# Folders that are usually build output but sometimes the submission itself.
REVIEW_DIRS = {
    "build": "build-output", "dist": "build-output", "target": "build-output",
    "out": "build-output", "_site": "build-output", "bin": "build-output",
    "obj": "build-output",
}
# Visual Studio output folders: deleted when they hold compiler intermediates.
VS_BUILD_DIRS = {"Debug", "Release", "x64", "x86", "ARM64"}
VS_MARKERS = {".pdb", ".ilk", ".obj", ".tlog", ".idb", ".iobj", ".ipdb", ".lastbuildstate"}
JUNK_FILE_NAMES = {".ds_store", "thumbs.db", "desktop.ini", "ehthumbs.db"}
JUNK_FILE_EXT = {  # compiler / IDE intermediates
    ".pyc", ".pyo", ".obj", ".pdb", ".ilk", ".ipch", ".idb", ".iobj", ".ipdb",
    ".tlog", ".lastbuildstate", ".sdf", ".pch", ".ncb", ".suo",
}
REVIEW_FILE_EXT = {".exe", ".o", ".class", ".dll", ".so", ".a", ".lib", ".out"}

# Reported, never deleted: they should not travel inside an archive or a ZIP.
SECRET_NAMES = {"credentials.json", "token.json", ".env", "id_rsa", "id_ed25519", "service_account.json"}

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".wmv"}
NO_DEFLATE_EXT = IMAGE_EXT | VIDEO_EXT | {".zip", ".7z", ".rar", ".gz", ".mp3",
                                          ".m4a", ".heic", ".docx", ".xlsx", ".pptx"}

DEFAULTS = dict(max_edge=2000, min_image_kb=500, quality=82, dup_min_mb=1.0)

# ---------------------------------------------------------- path helpers ----


def lp(p: Path | str) -> str:
    """Long-path form on Windows, so node_modules depth does not break os calls."""
    s = os.path.abspath(str(p))
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        s = "\\\\?\\" + s
    return s


def mb(n: float) -> str:
    if n >= 1024 ** 3:
        return f"{n / 1024 ** 3:.2f} GB"
    return f"{n / 1024 ** 2:.1f} MB"


def tree_size(path: str) -> tuple[int, int]:
    total = files = 0
    for root, dirs, fs in os.walk(path):
        for f in fs:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
                files += 1
            except OSError:
                pass
    return total, files


def private_out() -> Path:
    base = Path(os.environ.get("AINEDU_PRIVATE", Path.home() / "ainedu-private"))
    out = base / "out" / "archive"
    out.mkdir(parents=True, exist_ok=True)
    return out

# ------------------------------------------------------------------ scan ----


class Plan:
    def __init__(self):
        self.rows = []  # (active, action, rel, category, cls, size, saving, note)

    def add(self, active, action, rel, category, cls, size, saving, note=""):
        self.rows.append((active, action, rel, category, cls, size, saving, note))

    def __len__(self):
        return len(self.rows)


def image_info(path: str):
    from PIL import Image
    try:
        with Image.open(path) as im:
            return im.size, im.mode, im.format, ("transparency" in im.info)
    except Exception:
        return None


def encode_estimate(path: str, max_edge: int, quality: int, to_jpg: bool) -> int | None:
    """Re-encode in memory and return the new size, or None on failure."""
    from PIL import Image, ImageOps
    try:
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im)
            im.thumbnail((max_edge, max_edge))
            buf = io.BytesIO()
            fmt = "JPEG" if to_jpg or path.lower().endswith((".jpg", ".jpeg")) else None
            if fmt == "JPEG":
                im.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True)
            else:
                im.save(buf, format=Image.open(path).format, optimize=True)
            return buf.tell()
    except Exception:
        return None


def in_code_repo(dirpath: str, root: str, cache: dict) -> bool:
    """True if dirpath or a parent (up to root) holds .git or package.json."""
    d, seen = dirpath, []
    while True:
        if d in cache:
            result = cache[d]
            break
        seen.append(d)
        if any(os.path.exists(os.path.join(d, m)) for m in (".git", "package.json")):
            result = True
            break
        if os.path.normcase(d) == os.path.normcase(root) or os.path.dirname(d) == d:
            result = False
            break
        d = os.path.dirname(d)
    for s in seen:
        cache[s] = result
    return result


def repo_root(dirpath: str, root: str, cache: dict) -> str | None:
    """Nearest folder at or above dirpath (below root) that holds .git, else None."""
    d, seen = dirpath, []
    while True:
        if d in cache:
            result = cache[d]
            break
        seen.append(d)
        if os.path.isdir(os.path.join(d, ".git")):
            result = d
            break
        if os.path.normcase(d) == os.path.normcase(root) or os.path.dirname(d) == d:
            result = None
            break
        d = os.path.dirname(d)
    for x in seen:
        cache[x] = result
    return result


def has_vs_markers(path: str) -> bool:
    for _, _, fs in os.walk(path):
        if any(os.path.splitext(f)[1].lower() in VS_MARKERS for f in fs):
            return True
    return False


def scan(root: str, max_edge: int, min_image_kb: int, quality: int, dup_min_mb: float,
         git_min_mb: float = 5.0, sample: int = 25, seed: int = 1):
    root = lp(root)
    plan = Plan()
    stats = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # cls -> cat -> [n, bytes]
    totals = defaultdict(lambda: [0, 0])                       # cls -> [files, bytes]
    git = defaultdict(lambda: [0, 0])
    report = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # cls -> kind -> [n, bytes]
    by_size = defaultdict(list)
    shrink_candidates = []
    zips = []
    repo_cache: dict = {}

    def cls_of(path: str) -> str:
        rel = os.path.relpath(path, root)
        first = rel.split(os.sep)[0]
        return first if os.path.isdir(os.path.join(root, first)) else "(loose files)"

    for dirpath, dirnames, filenames in os.walk(root):
        cls = cls_of(dirpath) if dirpath != root else "(loose files)"
        keep = []
        for d in dirnames:
            full = os.path.join(dirpath, d)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                continue
            is_venv = os.path.exists(os.path.join(full, "pyvenv.cfg")) or \
                os.path.isdir(os.path.join(full, "conda-meta"))
            if d in JUNK_DIRS or is_venv:
                cat = "python-venv" if is_venv else JUNK_DIRS[d]
                size, n = tree_size(full)
                plan.add(True, "DELETE", rel, cat, cls_of(full), size, size, f"{n} files")
                stats[cls_of(full)][cat][0] += 1
                stats[cls_of(full)][cat][1] += size
                totals[cls_of(full)][1] += size
                totals[cls_of(full)][0] += n
            elif d in VS_BUILD_DIRS and has_vs_markers(full):
                size, n = tree_size(full)
                plan.add(True, "DELETE", rel, "visual-studio-build", cls_of(full), size, size, f"{n} files")
                stats[cls_of(full)]["visual-studio-build"][0] += 1
                stats[cls_of(full)]["visual-studio-build"][1] += size
                totals[cls_of(full)][1] += size
                totals[cls_of(full)][0] += n
            elif d == ".git":
                size, n = tree_size(full)
                git[cls_of(full)][0] += 1
                git[cls_of(full)][1] += size
                if size >= git_min_mb * 1024 * 1024:
                    plan.add(False, "GITLOG", os.path.relpath(dirpath, root) if dirpath != root else ".",
                             "git history -> text (review)", cls_of(full), size, size, f"{n} files in .git")
                    stats[cls_of(full)]["git history -> text (review)"][0] += 1
                    stats[cls_of(full)]["git history -> text (review)"][1] += size
                totals[cls_of(full)][1] += size
                totals[cls_of(full)][0] += n
            elif d in REVIEW_DIRS and in_code_repo(dirpath, root, repo_cache):
                size, n = tree_size(full)
                plan.add(False, "DELETE", rel, "build-output (review)", cls_of(full), size, size, f"{n} files")
                stats[cls_of(full)]["build-output (review)"][0] += 1
                stats[cls_of(full)]["build-output (review)"][1] += size
                totals[cls_of(full)][1] += size
                totals[cls_of(full)][0] += n
            else:
                keep.append(d)
        dirnames[:] = keep

        for f in filenames:
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, root)
            try:
                size = os.lstat(full).st_size
            except OSError:
                continue
            c = cls_of(full)
            totals[c][0] += 1
            totals[c][1] += size
            low = f.lower()
            ext = os.path.splitext(low)[1]
            if low in SECRET_NAMES or ext in {".pem", ".key"} or low.startswith("client_secret"):
                report[c]["sign-in/secret files: move out"][0] += 1
                report[c]["sign-in/secret files: move out"][1] += size
            if low in JUNK_FILE_NAMES or f.startswith("~$") or f.startswith(".~lock."):
                plan.add(True, "DELETE", rel, "os-junk", c, size, size)
                stats[c]["os-junk"][0] += 1
                stats[c]["os-junk"][1] += size
            elif ext in JUNK_FILE_EXT:
                plan.add(True, "DELETE", rel, "compiler-intermediate", c, size, size)
                stats[c]["compiler-intermediate"][0] += 1
                stats[c]["compiler-intermediate"][1] += size
            elif ext in REVIEW_FILE_EXT:
                plan.add(False, "DELETE", rel, "binary (review)", c, size, size)
                stats[c]["binary (review)"][0] += 1
                stats[c]["binary (review)"][1] += size
            elif ext in IMAGE_EXT:
                report[c]["images"][0] += 1
                report[c]["images"][1] += size
                if size >= min_image_kb * 1024 or ext in {".bmp", ".tif", ".tiff"}:
                    info = image_info(full)
                    if info is None:
                        report[c]["unreadable images"][0] += 1
                        continue
                    (w, h), mode, fmt, transp = info
                    big = max(w, h) > max_edge
                    code = in_code_repo(dirpath, root, repo_cache)
                    photo_png = ext == ".png" and not transp and mode in ("RGB", "P", "L") and size > 1024 * 1024
                    if ext in {".bmp", ".tif", ".tiff"} or (photo_png and not code):
                        action = "TOJPG"
                    elif big or ext in {".jpg", ".jpeg"}:
                        action = "SHRINK"
                    else:
                        continue
                    shrink_candidates.append([action, rel, full, c, size, f"{w}x{h} {fmt}", code])
            elif ext == ".heic":
                report[c]["HEIC images (not handled)"][0] += 1
                report[c]["HEIC images (not handled)"][1] += size
            elif ext in VIDEO_EXT:
                report[c]["videos"][0] += 1
                report[c]["videos"][1] += size
            elif ext == ".pdf":
                report[c]["PDFs"][0] += 1
                report[c]["PDFs"][1] += size
            elif ext == ".zip":
                zips.append((full, rel, c, size))
            if size >= dup_min_mb * 1024 * 1024 and ext not in IMAGE_EXT | {".zip"}:
                by_size[size].append((full, rel, c))
            elif ext in IMAGE_EXT and size >= dup_min_mb * 1024 * 1024:
                by_size[size].append((full, rel, c))

    # --- image savings: encode a random sample per class, apply mean ratio to the rest
    rng = random.Random(seed)
    ratio = {}
    groups = defaultdict(list)
    for cand in shrink_candidates:
        groups[(cand[3], cand[0])].append(cand)
    for key, items in groups.items():
        picked = rng.sample(items, min(sample, len(items)))
        rs = []
        for action, rel, full, c, size, desc, code in picked:
            new = encode_estimate(full, max_edge, quality, action == "TOJPG")
            if new is not None:
                rs.append(min(new / size, 1.0))
        ratio[key] = sum(rs) / len(rs) if rs else 1.0
    for action, rel, full, c, size, desc, code in shrink_candidates:
        saving = int(size * (1 - ratio[(c, action)]))
        if saving < 50 * 1024:
            continue
        note = desc + ("  (in a code repo: kept as same name)" if code else "")
        cat = "image -> jpg" if action == "TOJPG" else "image shrink"
        plan.add(True, action, rel, cat, c, size, saving, note)
        stats[c][cat][0] += 1
        stats[c][cat][1] += saving

    # --- ZIPs whose contents already sit next to them
    for full, rel, c, size in zips:
        parent = os.path.dirname(full)
        stem = os.path.splitext(os.path.basename(full))[0]
        try:
            with zipfile.ZipFile(full) as z:
                members = [i for i in z.infolist() if not i.is_dir()]
        except Exception:
            report[c]["unreadable ZIPs"][0] += 1
            continue
        if not members:
            continue
        found = 0
        for m in members:
            for base in (parent, os.path.join(parent, stem)):
                p = os.path.join(base, *m.filename.split("/"))
                if os.path.isfile(p) and os.path.getsize(p) == m.file_size:
                    found += 1
                    break
        share = found / len(members)
        if share >= 0.95:
            plan.add(True, "DELETE", rel, "zip already extracted", c, size, size,
                     f"{found}/{len(members)} files found unzipped beside it")
            stats[c]["zip already extracted"][0] += 1
            stats[c]["zip already extracted"][1] += size
        else:
            report[c]["other ZIPs (kept)"][0] += 1
            report[c]["other ZIPs (kept)"][1] += size

    # --- exact duplicates (same size, then same SHA-256), within one class
    planned = {r[2] for r in plan.rows if r[0] and r[1] == "DELETE"}
    root_cache: dict = {}
    for size, items in by_size.items():
        if len(items) < 2:
            continue
        hashes = defaultdict(list)
        for full, rel, c in items:
            if any(rel == p or rel.startswith(p + os.sep) for p in planned):
                continue
            h = hashlib.sha256()
            with open(full, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            hashes[(c, h.hexdigest())].append(rel)
        for (c, _), rels in hashes.items():
            if len(rels) < 2:
                continue
            # Only copies inside one repo are safe to drop. The same file in two
            # students' folders (a starter file, or one copied from another) or in
            # two snapshots of a class (midterm / FINAL) is part of each submission.
            units = defaultdict(list)
            for r in rels:
                units[repo_root(os.path.join(root, os.path.dirname(r)), root, root_cache)].append(r)
            kept = len(rels) - sum(len(g) - 1 for u, g in units.items() if u is not None)
            if kept > 1:
                report[c]["same file, several folders (kept)"][0] += 1
                report[c]["same file, several folders (kept)"][1] += size * (kept - 1)
            for unit, group in units.items():
                if unit is None or len(group) < 2:
                    continue
                group.sort(key=lambda r: (r.count(os.sep), len(r)))
                for r in group[1:]:
                    plan.add(False, "DELETE", r, "duplicate (review)", c, size, size, f"same as: {group[0]}")
                    stats[c]["duplicate (review)"][0] += 1
                    stats[c]["duplicate (review)"][1] += size

    return plan, stats, totals, git, report


def write_plan(plan: Plan, root: str, path: Path, args) -> None:
    order = {"DELETE": 0, "GITLOG": 1, "TOJPG": 2, "SHRINK": 3}
    rows = sorted(plan.rows, key=lambda r: (r[4], not r[0], r[3], order[r[1]], r[2]))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"# Pre-archive clean-up plan\n# root: {os.path.abspath(root)}\n")
        fh.write(f"# made: {datetime.now():%Y-%m-%d %H:%M}  max-edge={args.max_edge} quality={args.quality}\n")
        fh.write("# Lines starting with # are skipped. Delete a line to keep that item;\n")
        fh.write("# remove the leading '# ' from a (review) line to include it.\n")
        fh.write("# ACTION<TAB>path<TAB># category | size | saving | note\n\n")
        current = None
        for active, action, rel, cat, cls, size, saving, note in rows:
            if cls != current:
                fh.write(f"\n# ===== {cls} =====\n")
                current = cls
            line = f"{action}\t{rel.replace(os.sep, '/')}\t# {cat} | {mb(size)} | saves {mb(saving)}"
            if note:
                line += f" | {note}"
            fh.write(line + "\n" if active else "# " + line + "\n")


def print_summary(root, plan, stats, totals, git, report):
    print(f"\nRoot: {os.path.basename(os.path.abspath(root.replace(chr(92)*2+'?'+chr(92), '')))}")
    grand_before = sum(t[1] for t in totals.values())
    grand_active = sum(r[6] for r in plan.rows if r[0])
    grand_review = sum(r[6] for r in plan.rows if not r[0])
    for cls in sorted(totals):
        n, size = totals[cls]
        print(f"\n== {cls}: {n} files, {mb(size)}")
        cats = stats.get(cls, {})
        for cat, (k, b) in sorted(cats.items(), key=lambda kv: -kv[1][1]):
            print(f"   {cat:<26} {k:>6}   saves {mb(b):>10}")
        if git.get(cls):
            print(f"   {'.git folders (kept)':<26} {git[cls][0]:>6}   {mb(git[cls][1]):>16}")
        for kind, (k, b) in sorted(report.get(cls, {}).items()):
            print(f"   {kind + ' (info)':<26} {k:>6}   {mb(b):>16}")
    print(f"\nTotal now: {mb(grand_before)}")
    print(f"Planned (active lines) saves about {mb(grand_active)}  -> about {mb(grand_before - grand_active)}")
    print(f"Review lines (commented out) would save another {mb(grand_review)}")

# ----------------------------------------------------------------- apply ----


def _onerror(func, path, exc):
    try:
        os.chmod(path, stat.S_IWRITE)  # .git objects are read-only on Windows
        func(path)
    except Exception:
        raise


def read_plan(path: str):
    out = []
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        s = line.rstrip("\n")
        if not s.strip() or s.lstrip().startswith("#"):
            continue
        parts = s.split("\t")
        if len(parts) < 2 or parts[0] not in ("DELETE", "SHRINK", "TOJPG", "GITLOG"):
            raise SystemExit(f"plan line {i}: cannot read: {s[:80]!r}")
        out.append((parts[0], parts[1].strip()))
    return out


def shrink(path: str, max_edge: int, quality: int, to_jpg: bool) -> tuple[int, str]:
    from PIL import Image, ImageOps
    before = os.path.getsize(path)
    st = os.stat(path)
    with Image.open(path) as im:
        fmt = im.format
        im = ImageOps.exif_transpose(im)
        im.thumbnail((max_edge, max_edge))
        if to_jpg or fmt == "JPEG":
            target = os.path.splitext(path)[0] + ".jpg" if to_jpg else path
            if to_jpg and os.path.exists(target) and os.path.normcase(target) != os.path.normcase(path):
                target = os.path.splitext(path)[0] + "-photo.jpg"
            tmp = target + ".tmp"
            im.convert("RGB").save(tmp, "JPEG", quality=quality, optimize=True)
        else:
            target = path
            tmp = path + ".tmp"
            im.save(tmp, format=fmt, optimize=True)
    after = os.path.getsize(tmp)
    # Keep the original unless the gain is real: re-encoding an already-shrunk
    # JPEG again (a plan run twice) would only lose quality.
    if after > 0.8 * before and not to_jpg:
        os.remove(tmp)
        return 0, path
    os.replace(tmp, target)
    os.utime(target, (st.st_atime, st.st_mtime))
    if to_jpg and os.path.normcase(target) != os.path.normcase(path):
        os.remove(path)
    return before - after, target


def git_to_text(repo: str) -> int:
    """Write the full commit history beside the work, then remove .git."""
    import subprocess
    run = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True,
                                    text=True, encoding="utf-8", errors="replace")
    log = run("log", "--all", "--date=iso", "--stat",
              "--format=commit %H%nAuthor: %an <%ae>%nDate:   %ad%nRefs:   %D%n%n    %s%n%b")
    if log.returncode != 0:
        raise RuntimeError(f"git log failed: {log.stderr.strip()[:200]}")
    remote = run("remote", "-v").stdout
    status = run("status", "--short").stdout
    with open(os.path.join(repo, "GIT_HISTORY.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"Commit history saved {datetime.now():%Y-%m-%d} before removing .git for archiving.\n")
        fh.write("Remotes:\n" + remote + "\nUncommitted changes at that time:\n" + (status or "(none)\n"))
        fh.write("\n" + log.stdout)
    g = os.path.join(repo, ".git")
    size = tree_size(g)[0]
    shutil.rmtree(g, onexc=_onerror)
    return size


def apply(root: str, plan_path: str, yes: bool, max_edge: int, quality: int):
    root_l = lp(root)
    items = read_plan(plan_path)
    log_path = private_out() / f"{os.path.basename(os.path.abspath(root))}-applied-{datetime.now():%Y%m%d-%H%M%S}.csv"
    counts = defaultdict(lambda: [0, 0])
    errors = 0
    writer = None
    if yes:
        fh = open(log_path, "w", newline="", encoding="utf-8-sig")
        writer = csv.writer(fh)
        writer.writerow(["action", "path", "bytes_saved", "result"])
    for action, rel in items:
        full = os.path.normpath(os.path.join(root_l, rel.replace("/", os.sep)))
        if not os.path.normcase(full).startswith(os.path.normcase(root_l) + os.sep):
            print(f"  refused (outside root): line for {action}")
            errors += 1
            continue
        if not os.path.exists(full):
            counts["missing (skipped)"][0] += 1
            if writer:
                writer.writerow([action, rel, 0, "missing"])
            continue
        if action == "GITLOG" and not os.path.isdir(os.path.join(full, ".git")):
            counts["missing (skipped)"][0] += 1
            continue
        if not yes:
            target = os.path.join(full, ".git") if action == "GITLOG" else full
            size = tree_size(target)[0] if os.path.isdir(target) else os.path.getsize(target)
            counts[action][0] += 1
            counts[action][1] += size
            continue
        try:
            if action == "DELETE":
                size = tree_size(full)[0] if os.path.isdir(full) else os.path.getsize(full)
                if os.path.isdir(full):
                    shutil.rmtree(full, onexc=_onerror)
                else:
                    os.chmod(full, stat.S_IWRITE)
                    os.remove(full)
                saved, result = size, "deleted"
            elif action == "GITLOG":
                saved, result = git_to_text(full), "history written, .git removed"
            else:
                saved, target = shrink(full, max_edge, quality, action == "TOJPG")
                result = "converted" if action == "TOJPG" else ("shrunk" if saved else "already small")
            counts[action][0] += 1
            counts[action][1] += saved
            writer.writerow([action, rel, saved, result])
        except Exception as e:
            errors += 1
            writer.writerow([action, rel, 0, f"error: {type(e).__name__}: {e}"])
    print("\nWould do:" if not yes else "\nDone:")
    for k, (n, b) in counts.items():
        print(f"   {k:<20} {n:>6}   {mb(b) if b else ''}")
    if errors:
        print(f"   errors: {errors} (see the log)")
    if yes:
        fh.close()
        print(f"Log (has paths, keep private): {log_path}")
    else:
        print("Dry run only. Add --yes to carry it out.")

# --------------------------------------------------------------- archive ----


def zip_folder(src: str, dest_zip: Path, base_name: str) -> tuple[int, int]:
    dest_zip.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest_zip.with_suffix(".zip.part")
    n = 0
    with zipfile.ZipFile(tmp, "w", allowZip64=True) as z:
        for dirpath, dirnames, filenames in os.walk(src):
            dirnames.sort()
            for f in sorted(filenames):
                full = os.path.join(dirpath, f)
                arc = os.path.join(base_name, os.path.relpath(full, src)).replace(os.sep, "/")
                ext = os.path.splitext(f)[1].lower()
                ct = zipfile.ZIP_STORED if ext in NO_DEFLATE_EXT else zipfile.ZIP_DEFLATED
                try:
                    z.write(full, arc, compress_type=ct, compresslevel=6 if ct == zipfile.ZIP_DEFLATED else None)
                except ValueError:  # timestamps before 1980
                    info = zipfile.ZipInfo(arc, (1980, 1, 1, 0, 0, 0))
                    with open(full, "rb") as fh:
                        z.writestr(info, fh.read(), compress_type=ct)
                n += 1
            if not filenames and not dirnames:  # keep empty folders
                z.writestr(os.path.join(base_name, os.path.relpath(dirpath, src)).replace(os.sep, "/") + "/", b"")
    with zipfile.ZipFile(tmp) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit(f"ZIP check failed on one member of {dest_zip.name}; kept as .part")
        count = sum(1 for i in z.infolist() if not i.is_dir())
    if count != n:
        raise SystemExit(f"{dest_zip.name}: wrote {n} files but found {count}")
    os.replace(tmp, dest_zip)
    return n, dest_zip.stat().st_size


def describe(src: str) -> dict:
    """What is in a class folder: counts, types, dates, top-level folders."""
    info = {"files": 0, "bytes": 0, "ext": defaultdict(lambda: [0, 0]), "oldest": None, "newest": None,
            "folders": [], "git_history": 0}
    for dirpath, dirnames, filenames in os.walk(src):
        for f in filenames:
            try:
                st = os.lstat(os.path.join(dirpath, f))
            except OSError:
                continue
            info["files"] += 1
            info["bytes"] += st.st_size
            e = os.path.splitext(f)[1].lower() or "(none)"
            info["ext"][e][0] += 1
            info["ext"][e][1] += st.st_size
            t = st.st_mtime
            info["oldest"] = t if info["oldest"] is None else min(info["oldest"], t)
            info["newest"] = t if info["newest"] is None else max(info["newest"], t)
            if f == "GIT_HISTORY.txt":
                info["git_history"] += 1
    for e in sorted(os.scandir(src), key=lambda e: e.name.lower()):
        if e.is_dir():
            b, n = tree_size(e.path)
            info["folders"].append((e.name, n, b))
    return info


def cleanup_log(semester: str) -> dict:
    """Per class: what `apply` did, read from the logs in ainedu-private."""
    out = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for log in sorted(private_out().glob(f"{semester}-applied-*.csv")):
        with open(log, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                if r["result"] in ("missing", "already small") or r["result"].startswith("error"):
                    continue
                cls = r["path"].split("/")[0]
                out[cls][r["action"]][0] += 1
                out[cls][r["action"]][1] += int(r["bytes_saved"] or 0)
    return out


def keep_until(semester: str, years: int = 5) -> str:
    import re
    m = re.search(r"(20\d\d)-([12])", semester)
    if not m:
        return "the end of term + 5 years"
    y, term = int(m[1]), int(m[2])
    return f"{y + years}-08-31" if term == 1 else f"{y + 1 + years}-02-28"


ACTION_WORDS = {"DELETE": "files or folders removed (caches, build output, duplicates in one repo, OS junk)",
                "SHRINK": "photos resized to 2000 px", "TOJPG": "images converted to JPEG",
                "GITLOG": "repos whose .git history was replaced by GIT_HISTORY.txt"}


def _day(t):
    return datetime.fromtimestamp(t).strftime("%Y-%m-%d") if t else "?"


def class_readme(name: str, semester: str, info: dict, cleaned: dict) -> str:
    lines = [f"# {name} ({semester})", "",
             f"Archived {datetime.now():%Y-%m-%d} with `pre_archive_cleanup.py`.", "",
             f"- Files: {info['files']}, {mb(info['bytes'])} before zipping",
             f"- File dates: {_day(info['oldest'])} to {_day(info['newest'])}",
             f"- Keep until: {keep_until(semester)} (5 years; check your university's rule), "
             "then delete: it holds students' personal information.", "",
             "## Folders", "", "| Folder | Files | Size |", "|---|---:|---:|"]
    lines += [f"| {f} | {n} | {mb(b)} |" for f, n, b in info["folders"]] or ["| (no folders) | | |"]
    lines += ["", "## File types", "", "| Type | Files | Size |", "|---|---:|---:|"]
    for e, (n, b) in sorted(info["ext"].items(), key=lambda kv: -kv[1][1])[:12]:
        lines.append(f"| {e} | {n} | {mb(b)} |")
    lines += ["", "## Cleaned before archiving", ""]
    if cleaned:
        for a, (n, b) in cleaned.items():
            lines.append(f"- {n} {ACTION_WORDS.get(a, a)}: saved {mb(b)}")
    else:
        lines.append("- No clean-up log found for this class.")
    if info["git_history"]:
        lines += ["", f"{info['git_history']} repos have a `GIT_HISTORY.txt`: every commit's date, author, message "
                  "and changed files. Old versions of the files themselves were not kept."]
    lines += ["", "Student folders and files keep their original names. Treat this archive as private."]
    return "\n".join(lines) + "\n"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def add_readme(zip_path: Path, name: str, text: str) -> bool:
    arc = f"{name}/ARCHIVE-README.md"
    with zipfile.ZipFile(zip_path) as z:
        if arc in z.namelist():
            return False
    with zipfile.ZipFile(zip_path, "a", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        z.writestr(arc, text.encode("utf-8"))
    with zipfile.ZipFile(zip_path) as z:
        if z.testzip():
            raise SystemExit(f"ZIP check failed after adding the README to {zip_path.name}")
    return True


def finish(root_l: str, out: Path, semester: str, only: list[str] | None) -> None:
    """README in each class ZIP, loose files copied, ARCHIVE-SUMMARY.md beside them."""
    cleaned = cleanup_log(semester)
    rows = []
    for entry in sorted(os.scandir(root_l), key=lambda e: e.name.lower()):
        if not entry.is_dir() or (only and entry.name not in only):
            continue
        zp = out / f"{entry.name}.zip"
        if not zp.exists():
            print(f"  missing: {zp.name} (not archived yet)")
            continue
        info = describe(entry.path)
        added = add_readme(zp, entry.name, class_readme(entry.name, semester, info, cleaned.get(entry.name, {})))
        with zipfile.ZipFile(zp) as z:
            n = sum(1 for i in z.infolist() if not i.is_dir())
        rows.append((zp.name, n, zp.stat().st_size, info, sha256(zp)))
        print(f"  {zp.name}: {'README added' if added else 'README already there'}, checksum taken")
    loose = [e for e in os.scandir(root_l) if e.is_file()] if not only else []
    for e in loose:
        shutil.copy2(e.path, out / e.name)
    if loose:
        print(f"  copied {len(loose)} loose file(s) from the top level")
    if only:
        return  # one class for someone else: no semester summary
    total = sum(r[2] for r in rows)
    src = os.path.abspath(root_l[4:] if root_l.startswith("\\\\?\\") else root_l)
    lines = [f"# {semester}: archive summary", "",
             f"Made {datetime.now():%Y-%m-%d %H:%M} from `{src}`.", "",
             f"Keep until **{keep_until(semester)}** (5 years after the end of term; check your university's rule). "
             "After that, delete the student work: Korean privacy law expects personal information to be destroyed "
             "once its retention period is over. Your own teaching materials can stay.", "",
             f"{len(rows)} class ZIPs, {mb(total)} in total. Each ZIP holds an `ARCHIVE-README.md` with its folders, "
             "file types and what was cleaned.", "",
             "| ZIP | Files | Size | Dates | Cleaned | SHA-256 (start) |", "|---|---:|---:|---|---|---|"]
    for name, n, size, info, h in rows:
        c = cleaned.get(name[:-4], {})
        ctext = ", ".join(f"{k} {v[0]}" for k, v in c.items()) or "–"
        lines.append(f"| {name} | {n} | {mb(size)} | {_day(info['oldest'])} – {_day(info['newest'])} | {ctext} | `{h[:16]}` |")
    if loose:
        lines += ["", "## Loose files (copied as they are)", ""] + [f"- {e.name}" for e in loose]
    example = rows[0][0] if rows else "class.zip"
    lines += ["", "## Check a ZIP later", "",
              "Compare its SHA-256 with the full value in `checksums.sha256`:", "",
              "```", f'certutil -hashfile "{example}" SHA256        (Windows)',
              "shasum -a 256 -c checksums.sha256          (Mac/Linux: checks every ZIP)", "```", "",
              "A different value means the file changed or the drive is failing: use your second copy.",
              "Keep two copies on different drives (or one drive and one cloud).", ""]
    (out / "ARCHIVE-SUMMARY.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "checksums.sha256").write_text("".join(f"{h}  {name}\n" for name, n, size, info, h in rows), encoding="utf-8")
    print(f"  wrote ARCHIVE-SUMMARY.md and checksums.sha256 in {out}")


def archive(root: str, dest: str, whole: bool, only: list[str] | None, per_class: bool, summary_only: bool = False):
    root_l = lp(root)
    name = os.path.basename(os.path.abspath(root))
    out = Path(dest) / name
    if per_class and not summary_only:
        for entry in sorted(os.scandir(root_l), key=lambda e: e.name):
            if not entry.is_dir() or (only and entry.name not in only):
                continue
            t = time.time()
            n, size = zip_folder(entry.path, out / f"{entry.name}.zip", entry.name)
            print(f"  {entry.name}.zip: {n} files, {mb(size)}, checked ({time.time() - t:.0f}s)")
    if whole and not summary_only:
        t = time.time()
        n, size = zip_folder(root_l, Path(dest) / f"{name}.zip", name)
        print(f"  {name}.zip: {n} files, {mb(size)}, checked ({time.time() - t:.0f}s)")
    out.mkdir(parents=True, exist_ok=True)
    finish(root_l, out, name, only)

# ------------------------------------------------------------------ main ----


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "apply"):
        p = sub.add_parser(name)
        p.add_argument("root")
        if name == "apply":
            p.add_argument("plan")
            p.add_argument("--yes", action="store_true", help="really do it (default: dry run)")
        else:
            p.add_argument("--plan", help="where to write the plan (default: ainedu-private/out/archive/)")
            p.add_argument("--min-image-kb", type=int, default=DEFAULTS["min_image_kb"])
            p.add_argument("--dup-min-mb", type=float, default=DEFAULTS["dup_min_mb"])
            p.add_argument("--git-min-mb", type=float, default=5.0,
                           help="offer GITLOG for repos whose .git is at least this big")
        p.add_argument("--max-edge", type=int, default=DEFAULTS["max_edge"])
        p.add_argument("--quality", type=int, default=DEFAULTS["quality"])
    p = sub.add_parser("summarize", help="add READMEs, checksums and loose files to ZIPs already made")
    p.add_argument("root")
    p.add_argument("--dest", required=True)
    p = sub.add_parser("archive")
    p.add_argument("root")
    p.add_argument("--dest", required=True, help="e.g. the external drive folder")
    p.add_argument("--whole", action="store_true", help="also one ZIP of the whole folder")
    p.add_argument("--no-per-class", action="store_true", help="skip the one-ZIP-per-class step")
    p.add_argument("--only", nargs="+", help="class folder name(s) to ZIP")
    args = ap.parse_args(argv)

    if args.cmd == "scan":
        t = time.time()
        plan, stats, totals, git, report = scan(args.root, args.max_edge, args.min_image_kb,
                                                args.quality, args.dup_min_mb, args.git_min_mb)
        plan_path = Path(args.plan) if args.plan else \
            private_out() / f"{os.path.basename(os.path.abspath(args.root))}-plan.txt"
        write_plan(plan, args.root, plan_path, args)
        print_summary(args.root, plan, stats, totals, git, report)
        print(f"\nPlan (has paths, keep private): {plan_path}   [{time.time() - t:.0f}s]")
    elif args.cmd == "apply":
        apply(args.root, args.plan, args.yes, args.max_edge, args.quality)
    elif args.cmd == "summarize":
        archive(args.root, args.dest, False, None, True, summary_only=True)
    else:
        archive(args.root, args.dest, args.whole, args.only, not args.no_per_class)
    record_run("pre_archive_cleanup", near=args.root, step=args.cmd,
               **({"plan_items": len(plan)} if args.cmd == "scan" else {}))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
