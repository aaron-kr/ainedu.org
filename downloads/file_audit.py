"""File audit: find duplicate files, and check that a copy is complete.

    python file_audit.py scan    "D:/Teaching"               list duplicates, big files and clutter
    python file_audit.py move    duplicates.csv [--yes]      set the rows marked "move" aside
    python file_audit.py undo    moved.csv                   put them back
    python file_audit.py compare "D:/Old" "E:/Backup"        is everything in Old also in Backup?

It never deletes anything. `move` puts duplicates in a `_duplicates` folder inside
the folder you scanned; delete that folder yourself once nothing is missing.

`scan` can take several folders at once. Two files are duplicates only when their
contents are identical (SHA-256), whatever they are called. Every row starts as
"keep", except a copy in the same folder as its original ("report (1).docx" next to
"report.docx"): those start as "move". The same file in two different folders is left
to you: it may be two students handing in the same work.

Google Drive, OneDrive and similar streamed drives: opening a file there downloads
it, so by default files are matched by name and size only, listed as "possible"
and never moved. Add --read-cloud to download and compare them properly.

The screen shows totals only, never a file name, so it is safe to run inside an AI
session. The CSV files list full paths: open them yourself.
Python 3.10 or newer, no extra packages.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import sys
import time
from collections import Counter, defaultdict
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

SKIP_FILES = {".ds_store", "thumbs.db", "desktop.ini", "ehthumbs.db"}
CLUTTER = {"node_modules", ".git", ".venv", "venv", "site-packages", "__pycache__", ".ipynb_checkpoints",
           ".next", ".vs", ".gradle", ".jekyll-cache"}
COPY_NAME = re.compile(r"(\(\d+\)|[-_ ]copy( ?\(\d+\))?|복사본( ?\(\d+\))?|의 사본)$|^(copy of |사본 - )", re.I)
ASIDE = "_duplicates"
FIELDS = ["group", "action", "why", "size_mb", "path", "size", "sha256", "root"]
GDRIVE_MARK = ".shortcut" "-targets-by-id"  # hidden folder at the top of every Google Drive letter
RECALL = 0x1000 | 0x40000 | 0x400000  # Windows: file is not on this disk yet


def lp(p) -> str:
    """Long-path form on Windows, so very deep folders do not break os calls."""
    s = os.path.abspath(str(p))
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\") else s


def size_text(n: float) -> str:
    for unit in ("B", "KB", "MB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def is_streamed(root: str) -> bool:
    """Google Drive for desktop and macOS cloud folders carry no per-file mark: check the place."""
    p = os.path.abspath(root)
    drive = os.path.splitdrive(p)[0]
    if drive and not drive.startswith("\\\\") and os.path.exists(drive + "\\" + GDRIVE_MARK):
        return True
    return "/Library/CloudStorage/" in p


def walk(root: str, skip_clutter: bool):
    """Yield (path, size, not_on_disk). Links are not followed. Also counts clutter and errors."""
    root = os.path.abspath(root)
    cloud = is_streamed(root)
    clutter, errors = Counter(), 0
    files = []
    todo = [(root, None)]
    while todo:
        d, inside = todo.pop()
        try:
            entries = list(os.scandir(lp(d)))
        except OSError:
            errors += 1
            continue
        for e in entries:
            p = os.path.join(d, e.name)
            try:
                if e.is_symlink() or getattr(e, "is_junction", lambda: False)():
                    continue
                if e.is_dir(follow_symlinks=False):
                    if e.name != ASIDE:
                        todo.append((p, inside or (e.name if e.name in CLUTTER else None)))
                    continue
                if e.name.lower() in SKIP_FILES or e.name.startswith("~$"):
                    continue
                st = e.stat(follow_symlinks=False)
            except OSError:
                errors += 1
                continue
            if inside and skip_clutter:
                clutter[inside] += st.st_size
                clutter[inside, "n"] += 1
                continue
            files.append((p, st.st_size, cloud or bool(getattr(st, "st_file_attributes", 0) & RECALL)))
    return files, clutter, errors


def sha(path: str, quick: bool = False) -> str:
    h = hashlib.sha256()
    with open(lp(path), "rb") as f:
        if quick:
            h.update(f.read(65536))
        else:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
    return h.hexdigest()


def hash_or_none(path: str, quick: bool = False):
    try:
        return sha(path, quick)
    except OSError:
        return None


def same_file(a: str, b: str) -> bool:
    try:
        return os.path.samefile(lp(a), lp(b))  # two names for one file (hard link): no space to win
    except OSError:
        return False


def out_dir(name: str) -> Path:
    base = Path(os.environ.get("AINEDU_PRIVATE", Path.home() / "ainedu-private")) / "out" / "file-audit"
    label = re.sub(r"[^\w-]+", "-", name).strip("-") or "drive"
    d = base / f"{time.strftime('%Y%m%d-%H%M%S')}-{label}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_csv(path: Path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)


def read_csv(path: str):
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "cp949", "cp1252"):  # Excel may save in the system's own encoding
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        sys.exit("Could not read this CSV. In Excel, save it as 'CSV UTF-8'.")
    first = text.splitlines()[0] if text else ""
    rows = list(csv.DictReader(text.splitlines(True), delimiter=max(",;\t", key=first.count)))
    return rows


# ------------------------------------------------------------------ scan ----


def looks_like_copy(path: str) -> bool:
    return bool(COPY_NAME.search(os.path.splitext(os.path.basename(path))[0]))


def scan(roots, min_kb: float, read_cloud: bool):
    roots = [os.path.abspath(r) for r in roots]
    for r in roots:
        if not os.path.isdir(r):
            sys.exit("Folder not found. Put the path in quotes and use forward slashes.")
    files, clutter, errors, seen = [], Counter(), 0, set()
    for r in roots:
        found, c, e = walk(r, skip_clutter=True)
        clutter += c
        errors += e
        for p, s, cloud in found:
            key = os.path.normcase(p)
            if key not in seen:  # one folder may sit inside another
                seen.add(key)
                files.append((p, s, cloud and not read_cloud, r))
    print(f"{len(files):,} files, {size_text(sum(f[1] for f in files))}")

    by_size = defaultdict(list)
    for f in files:
        if f[1] >= max(1, min_kb * 1024):
            by_size[f[1]].append(f)
    groups = []  # (sha or "", [files])
    todo = [v for v in by_size.values() if len(v) > 1]
    if todo:
        print(f"Comparing contents of up to {sum(len(v) for v in todo):,} files of equal size ...", flush=True)
    for same in todo:
        names = defaultdict(list)
        for f in same:
            names[os.path.basename(f[0]).lower()].append(f)
        for v in names.values():  # not opened: name and size only
            if len(v) > 1 and any(f[2] for f in v):
                groups.append(("", v))
        quick = defaultdict(list)
        for f in same:
            if not f[2]:
                quick[hash_or_none(f[0], True)].append(f)
        errors += len(quick.pop(None, []))
        for v in quick.values():
            if len(v) < 2:
                continue
            full = defaultdict(list)
            for f in v:
                full[hash_or_none(f[0])].append(f)
            errors += len(full.pop(None, []))
            for h, w in full.items():
                uniq = []
                for f in w:
                    if not any(same_file(f[0], u[0]) for u in uniq):
                        uniq.append(f)
                if len(uniq) > 1:
                    groups.append((h, uniq))

    groups.sort(key=lambda g: -g[1][0][1] * (len(g[1]) - 1))
    rows, exact, extra, possible, marked, marked_b = [], 0, 0, 0, 0, 0
    for n, (h, v) in enumerate(groups, 1):
        v = sorted(v, key=lambda f: (looks_like_copy(f[0]), len(f[0]), f[0]))  # the original comes first
        if h:
            exact += len(v) - 1
            extra += v[0][1] * (len(v) - 1)
        else:
            possible += len(v) - 1
        stay_dirs = {os.path.dirname(v[0][0])}
        for i, (p, s, _, r) in enumerate(v):
            action, why = "keep", "original" if i == 0 else "same contents, other folder: you decide"
            if not h:
                why = "possible: same name and size, not opened"
            elif i and os.path.dirname(p) in stay_dirs:
                action, why = "move", "same folder as the original"
            if action == "move":
                marked += 1
                marked_b += s
            else:
                stay_dirs.add(os.path.dirname(p))
            rows.append(dict(group=n, action=action, why=why, size_mb=f"{s / 2**20:.2f}", path=p, size=s, sha256=h, root=r))
    out = out_dir(os.path.basename(roots[0]))
    write_csv(out / "duplicates.csv", FIELDS, rows)
    big = sorted(files, key=lambda f: -f[1])[:100]
    write_csv(out / "largest-files.csv", ["size_mb", "path"], [dict(size_mb=f"{f[1] / 2**20:.1f}", path=f[0]) for f in big])

    types, count = Counter(), Counter()
    for p, s, *_ in files:
        x = os.path.splitext(p)[1].lower()
        x = x if re.fullmatch(r"\.[a-z0-9]{1,6}", x) else "(other)"
        types[x] += s
        count[x] += 1
    print("\nBiggest file types")
    for x, s in types.most_common(6):
        print(f"  {x:<10}{size_text(s):>9}  {count[x]:>8,} files")
    if clutter:
        print("\nClutter (not searched for duplicates)")
        for x, s in sorted(((k, s) for k, s in clutter.items() if isinstance(k, str)), key=lambda t: -t[1]):
            print(f"  {x:<20}{size_text(s):>9}  {clutter[x, 'n']:>8,} files")
    print(f"\nDuplicates: {exact:,} extra copies, {size_text(extra)}")
    print(f"  marked \"move\" for you:  {marked:,} ({size_text(marked_b)})")
    print(f"  left for you to decide: {exact - marked:,} ({size_text(extra - marked_b)})")
    if possible:
        print(f"Possible duplicates on a cloud drive (name and size only): {possible:,}")
    if errors:
        print(f"Could not read: {errors:,} files or folders")
    print(f"\nNothing was changed. Lists (they hold file paths, keep them private):\n  {out}")
    print('Next: open duplicates.csv, check the "action" column, then run  move')
    record_run("file_audit", roots[0], files=len(files), duplicates=exact, mb=round(extra / 2**20))


# ------------------------------------------------------------ move / undo ----


def inside(path: str, root: str) -> bool:
    try:
        return os.path.commonpath([os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(root))]) == \
            os.path.normcase(os.path.abspath(root))
    except ValueError:
        return False


def move(plan: str, yes: bool):
    rows = read_csv(plan)
    if not rows or not {"group", "action", "path", "sha256", "root"} <= set(rows[0]):
        sys.exit("This is not a duplicates.csv from  scan.")
    groups = defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    done, size, skipped = [], 0, Counter()
    log = Path(plan).resolve().parent / f"moved-{stamp}.csv"
    f = open(log, "w", newline="", encoding="utf-8-sig") if yes else None
    w = csv.writer(f) if f else None
    if w:
        w.writerow(["from", "to"])
    for g in groups.values():
        go = [r for r in g if (r["action"] or "").strip().lower() == "move"]
        if not go:
            continue
        stay = [r for r in g if (r["action"] or "").strip().lower() != "move"]
        # At least one copy that stays must be there, unchanged, right now.
        keeper = next((r["path"] for r in stay if r["sha256"] and hash_or_none(r["path"]) == r["sha256"]), None)
        for r in go:
            p, root = os.path.abspath(r["path"]), os.path.abspath(r["root"])
            if not r["sha256"]:
                skipped["only a possible duplicate (not opened)"] += 1
            elif not keeper:
                skipped["no unchanged copy would stay"] += 1
            elif not inside(p, root) or same_file(p, keeper):
                skipped["not a separate file in the scanned folder"] += 1
            elif hash_or_none(p) != r["sha256"]:
                skipped["changed, in use or gone since the scan"] += 1
            else:
                to = os.path.join(root, ASIDE, stamp, os.path.relpath(p, root))
                n = os.path.getsize(lp(p))
                if yes:
                    try:
                        os.makedirs(lp(os.path.dirname(to)), exist_ok=True)
                        if os.path.exists(lp(to)):
                            raise FileExistsError
                        os.rename(lp(p), lp(to))
                    except OSError:
                        skipped["changed, in use or gone since the scan"] += 1
                        continue
                    w.writerow([p, to])
                    f.flush()
                done.append(p)
                size += n
    if f:
        f.close()
    print(f"{'Moved' if yes else 'Would move'}: {len(done):,} files, {size_text(size)}")
    for why, n in skipped.items():
        print(f"Skipped: {n:,} ({why})")
    if yes:
        print(f'They are in the "{ASIDE}" folder of the folder you scanned. The space is free once you delete it.')
        print(f"To put them back:  python file_audit.py undo \"{log}\"")
        record_run("file_audit_move", None, moved=len(done), mb=round(size / 2**20))
    else:
        print("This was a trial run. Add --yes to do it.")


def undo(log: str):
    rows, back, no = read_csv(log), 0, 0
    if not rows or not {"from", "to"} <= set(rows[0]):
        sys.exit("This is not a moved-....csv from  move.")
    for r in rows:
        a, b = lp(r["to"]), lp(r["from"])
        try:
            if os.path.exists(b) or not os.path.exists(a):
                raise OSError
            os.makedirs(os.path.dirname(b), exist_ok=True)
            os.rename(a, b)
            back += 1
        except OSError:
            no += 1
    print(f"Put back: {back:,} files" + (f". Not put back: {no:,} (gone, or a file with that name is there now)" if no else ""))


# --------------------------------------------------------------- compare ----


def compare(a: str, b: str, read_cloud: bool):
    for r in (a, b):
        if not os.path.isdir(r):
            sys.exit("Folder not found. Put the path in quotes and use forward slashes.")
    if inside(a, b) or inside(b, a):
        sys.exit("One folder is inside the other. Choose two separate folders.")
    fa, _, ea = walk(a, skip_clutter=False)
    fb, _, eb = walk(b, skip_clutter=False)
    print(f"First folder: {len(fa):,} files, {size_text(sum(f[1] for f in fa))}")
    print(f"Second folder: {len(fb):,} files, {size_text(sum(f[1] for f in fb))}", flush=True)
    by_size = defaultdict(list)
    for f in fb:
        by_size[f[1]].append(f)
    cache, same, likely, missing, unread = {}, 0, 0, [], 0

    def h(p):
        if p not in cache:
            cache[p] = hash_or_none(p)
        return cache[p]
    for p, s, cloud in fa:
        cand = by_size.get(s, [])
        name = os.path.basename(p).lower()
        cand = sorted(cand, key=lambda f: os.path.basename(f[0]).lower() != name)
        readable = [f for f in cand if read_cloud or not f[2]]
        mine = h(p) if readable and (read_cloud or not cloud) else None
        if mine and any(h(f[0]) == mine for f in readable):
            same += 1
        elif any(os.path.basename(f[0]).lower() == name and not read_cloud and (cloud or f[2]) for f in cand):
            likely += 1
        else:
            if readable and (read_cloud or not cloud) and mine is None:
                unread += 1
            missing.append(dict(size_mb=f"{s / 2**20:.2f}", path=p))
    print(f"\nIdentical file in the second folder: {same:,}")
    if likely:
        print(f"Same name and size, contents not opened (cloud drive): {likely:,}")
    print(f"NOT in the second folder: {len(missing):,}" + (f" ({unread:,} could not be read)" if unread else ""))
    if ea or eb:
        print(f"Could not list: {ea + eb:,} files or folders")
    if missing:
        out = out_dir("compare-" + os.path.basename(os.path.abspath(a)))
        write_csv(out / "missing.csv", ["size_mb", "path"], missing)
        print(f"List (keep private): {out / 'missing.csv'}")
    if missing or ea or eb:
        print("\nDo not delete the first folder yet.")
    elif likely:
        print("\nLooks complete, but contents were not compared. Add --read-cloud to be sure (it downloads the files).")
    else:
        print("\nEvery file in the first folder has an identical copy in the second.")
    record_run("file_audit_compare", a, files=len(fa), missing=len(missing))


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Find duplicate files, and check that a copy is complete. Never deletes.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scan", help="list duplicates, big files and clutter; changes nothing")
    p.add_argument("folder", nargs="+")
    p.add_argument("--min-kb", type=float, default=10, help="ignore smaller files (default 10)")
    p.add_argument("--read-cloud", action="store_true", help="download files from Google Drive etc. to compare them")
    p = sub.add_parser("move", help='set aside the rows marked "move" in duplicates.csv')
    p.add_argument("plan")
    p.add_argument("--yes", action="store_true", help="really do it (default: trial run)")
    p = sub.add_parser("undo", help="put moved files back")
    p.add_argument("log")
    p = sub.add_parser("compare", help="is every file of the first folder also in the second?")
    p.add_argument("first")
    p.add_argument("second")
    p.add_argument("--read-cloud", action="store_true", help="download files from Google Drive etc. to compare them")
    a = ap.parse_args(argv)
    if a.cmd == "scan":
        scan(a.folder, a.min_kb, a.read_cloud)
    elif a.cmd == "move":
        move(a.plan, a.yes)
    elif a.cmd == "undo":
        undo(a.log)
    else:
        compare(a.first, a.second, a.read_cloud)


if __name__ == "__main__":
    main()
