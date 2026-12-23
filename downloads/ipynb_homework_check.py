"""Notebook homework check: was each .ipynb run, did the student type anything, and when.

For homework handed in as Jupyter notebooks, where what you grade is effort:

    o   ran enough of the code cells (and answered, if the assignment asks)   2 points
    ~   ran less than half the code cells, no answers after the questions,
        the same Colab run as another student, or run / handed in too late    1 point
    |   the notebook is there (repo accepted) but nothing run, nothing typed  0 points (the final sheet can give some)
    \\   no notebook                                                           0 points

Errors in the output are listed, never counted against the student (old libraries
break). Deleted exercise cells cost nothing: only the cells that are there count.

Usage
    python ipynb_homework_check.py "<folder>" [--roster attendance.csv]
           [--originals "<folder of your own notebooks>"] [--late-after 2026-12-07]
           [--late-days 30] [--min-run 0.5] [--answers]

<folder> holds one sub-folder per assignment, in any of these layouts:
    GitHub Classroom download   <assignment>_submissions_<time>/<assignment>-<username>/…  (git history used)
    Classroom collector         _classroom/<assignment>/files/<학번>_<이름>_<file>.ipynb
    Google Drive download       <assignment>/<이름> - <file>.ipynb   ("[Template] …" files = your originals)
A folder of notebooks with no sub-folders is one assignment.

Who: a 학번 in the file or folder name; a GitHub username (from the repo folder, matched
to the roster with scores.csv or account_fixes.csv); or a name before " - ".
When: Colab's saved run times, else the student's last git commit, else the turn-in
time in the collector's _submissions.csv.
What was typed: cells that differ from your original (--originals or "[Template]"
files); without one, cells that most students do NOT share.

Output, written into <folder>:
    ipynb_marks.csv      one row per student (roster order): a mark per assignment, then points
    ipynb_notes.csv      one row per student and assignment: cells run, errors, cells typed,
                         answers, last activity and where it came from, why ~ or \\
    ipynb_settings.csv   per assignment: skip, due_date, min_run, need_answers. Edit and run
                         again: your values are kept. Team projects start as skip=yes.
    account_fixes.csv    usernames and names that matched no one: type the 학번 once.

The console shows counts only, never names.
"""
import sys as _sys
from pathlib import Path as _P
for _d in (_P(__file__).resolve().parent, _P(__file__).resolve().parents[1]): _sys.path.insert(0, str(_d))
try: from teachers import is_teacher
except ImportError: is_teacher = lambda name: False

import argparse
import collections
import csv
import datetime as dt
import difflib
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

NO_SUB, HALF, FULL = "\\", "~", "o"
ACCEPTED = "|"           # the repo / notebook is there, but nothing was run or typed (accepted, never worked on)
POINTS = {FULL: 2, HALF: 1, ACCEPTED: 0, NO_SUB: 0}
RANK = {FULL: 3, HALF: 2, ACCEPTED: 1, NO_SUB: 0}
ID_RE = re.compile(r"(?<!\d)(20\d{6,8})(?!\d)")
QUESTION_RE = re.compile(r"연습\s*문제|문제|질문|과제|생각해\s*보기|questions?\b|exercises?\b|quiz|reflection|토의|토론", re.I)
DRIVE_RE = re.compile(r"https?://(?:drive\.google\.com|colab\.research\.google\.com/drive)/\S+")
SKIP_DIRS = {".git", ".ipynb_checkpoints", "__pycache__", "node_modules", ".venv", "venv"}
KST = dt.timezone(dt.timedelta(hours=9))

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


# ── small helpers ───────────────────────────────────────────────────────────
def norm_name(s):
    return re.sub(r"[\s\-_.,()]", "", str(s or "")).lower()


def norm_src(src):
    s = "".join(src) if isinstance(src, list) else str(src or "")
    return re.sub(r"\s+", " ", s).strip()


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def close_ids(typed, roster_ids):
    out = []
    for r in roster_ids:
        if len(r) != len(typed):
            continue
        diff = [i for i, (x, y) in enumerate(zip(typed, r)) if x != y]
        if len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1
                              and typed[diff[0]] == r[diff[1]] and typed[diff[1]] == r[diff[0]]):
            out.append(r)
    return out


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_roster(path: Path):
    rows = read_csv(path)
    if not rows:
        return []
    keys = {k.lower().strip(): k for k in rows[0]}
    k_id = next((keys[k] for k in keys if k in ("id", "학번", "student id", "student number", "student num")), None)
    k_name = next((keys[k] for k in keys if k in ("name", "이름", "성명")), None)
    if not k_id:
        sys.exit(f"No id / 학번 column in {path.name}")
    out, seen = [], set()
    for r in rows:
        m = ID_RE.search(str(r.get(k_id) or "")) or re.search(r"\d{6,}", str(r.get(k_id) or ""))
        if m and m.group(0) not in seen:
            seen.add(m.group(0)); out.append((m.group(0), str(r.get(k_name) or "").strip()))
    return out


def to_kst(ms=None, iso=None):
    try:
        if ms is not None:
            return dt.datetime.fromtimestamp(ms / 1000, KST)
        if iso:
            t = dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
            return t.astimezone(KST) if t.tzinfo else t.replace(tzinfo=KST)
    except (ValueError, OSError, OverflowError):
        return None
    return None


def clean_stem(stem):
    """The notebook's own name, without the student's name/id and copy marks."""
    s = re.sub(r"^\[template\]\s*", "", stem, flags=re.I)
    s = re.sub(r"^\d{6,}_[^_]+_", "", s)                 # collector: 학번_이름_<file>
    s = re.sub(r"^.*? - ", "", s) if " - " in s else s
    s = ID_RE.sub("", s)
    s = re.sub(r"^[가-힣]{2,4}_", "", s)
    s = re.sub(r"의 사본|copy of|\(\d+\)|[-_ ]?student|[-_ ]?update", "", s, flags=re.I)
    return re.sub(r"[^0-9a-z가-힣]", "", s.lower())


# ── reading one notebook ────────────────────────────────────────────────────
def analyse(path: Path):
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    cells = []
    for c in nb.get("cells", []):
        src = norm_src(c.get("source", ""))
        if not src:
            continue
        ex = c.get("metadata", {}).get("executionInfo") or {}
        outs = c.get("outputs", []) if c.get("cell_type") == "code" else []
        cells.append({
            "type": c.get("cell_type"),
            "src": src,
            "run": c.get("cell_type") == "code" and (bool(c.get("execution_count")) or bool(outs)),
            "error": any(o.get("output_type") == "error" for o in outs),
            "ts": ex.get("timestamp"),
            "outs": hashlib.sha1(json.dumps([o.get("text") or o.get("data", {}).get("text/plain") for o in outs],
                                            ensure_ascii=False, default=str).encode()).hexdigest()[:10] if outs else "",
        })
    return cells


def git_times(repo: Path):
    """(first, last) commit times of the student's own commits, or (None, None)."""
    if not (repo / ".git").exists():
        return None, None
    try:
        out = subprocess.run(["git", "-C", str(repo), "log", "--format=%cI%x09%s"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return None, None
    times = []
    for line in out.splitlines():
        when, _, subj = line.partition("\t")
        if subj.strip() == "Initial commit" or subj.startswith("[Classroom") or "github-classroom" in subj.lower():
            continue
        t = to_kst(iso=when)
        if t:
            times.append(t)
    return (min(times), max(times)) if times else (None, None)


# ── finding assignments and students ────────────────────────────────────────
def assignment_name(folder: Path):
    return re.sub(r"_submissions_\d{4}_.*$", "", folder.name).strip()


def notebooks_in(folder: Path):
    out = []
    for p in folder.rglob("*.ipynb"):
        if not SKIP_DIRS.intersection(p.parts):
            out.append(p)
    return sorted(out)


def is_template(p: Path):
    return p.stem.lower().startswith("[template]") or any("template" in part.lower() for part in p.parts[-3:-1])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--roster", help="attendance CSV with id and name (default: newest attendance_*.csv nearby)")
    ap.add_argument("--originals", help="folder with your own (template) notebooks")
    ap.add_argument("--late-after", help="activity on or after this day (YYYY-MM-DD) counts as late")
    ap.add_argument("--late-days", type=int, default=30, help="days after an assignment's due_date that count as late")
    ap.add_argument("--min-run", type=float, default=0.5, help="share of code cells that must have been run")
    ap.add_argument("--answers", action="store_true", help="assignments with questions need answers (sets need_answers=yes)")
    a = ap.parse_args()

    root = Path(a.folder)
    scan = root / "_classroom" if (root / "_classroom").is_dir() else root
    late_after = dt.datetime.fromisoformat(a.late_after).replace(tzinfo=KST) if a.late_after else None

    # roster
    roster_path = Path(a.roster) if a.roster else None
    if roster_path is None:
        for d in (root, *root.parents[:2]):
            found = sorted(d.glob("attendance_*.csv"), key=lambda p: p.stat().st_mtime)
            if found:
                roster_path = found[-1]; break
    roster = read_roster(roster_path) if roster_path else []
    roster_ids = [s for s, _ in roster]
    roster_by_name = {norm_name(n): s for s, n in roster if n}
    names = dict(roster)

    fixes_path = root / "account_fixes.csv"
    fixes = {}
    if fixes_path.exists():
        for r in read_csv(fixes_path):
            m = re.search(r"\d{6,}", r.get("id") or "")
            if m:
                fixes[(r.get("kind", ""), r.get("account", "").lower())] = m.group(0)

    # originals
    originals = {}
    for p in (notebooks_in(Path(a.originals)) if a.originals else []) + [p for p in notebooks_in(scan) if is_template(p)]:
        cells = analyse(p)
        if cells is not None:
            originals.setdefault(clean_stem(p.stem), cells)

    # assignments
    subdirs = [d for d in sorted(scan.iterdir(), key=lambda d: natural_key(d.name))
               if d.is_dir() and d.name not in SKIP_DIRS and "template" not in d.name.lower() and notebooks_in(d)]
    groups = collections.OrderedDict()
    for d in subdirs or [scan]:
        groups.setdefault(assignment_name(d), []).append(d)

    settings_path = root / "ipynb_settings.csv"
    settings = {r["assignment"]: r for r in read_csv(settings_path)} if settings_path.exists() else {}

    unmatched = {}                       # (kind, account) -> note
    stem_for = {}                        # notebook -> its own name, when the student's name had to be cut off first
    user_info = {}                       # GitHub username -> names / id from scores.csv
    results = {}                         # (key, assignment) -> dict
    keys_seen = collections.OrderedDict()
    counts = collections.Counter()

    def match(kind, account, extra_names=(), extra_id=None):
        """Roster id for a student key, or None. Returns (id, how)."""
        if (kind, account.lower()) in fixes:
            return fixes[(kind, account.lower())], "account_fixes.csv"
        if kind == "id":
            if not roster_ids or account in roster_ids:
                return account, ""
            near = close_ids(account, roster_ids)
            return (near[0], "one digit off: check") if len(near) == 1 else (None, "")
        if extra_id and (not roster_ids or extra_id in roster_ids):
            return extra_id, "email"
        for n in (account, *extra_names):
            if norm_name(n) in roster_by_name:
                return roster_by_name[norm_name(n)], "name"
        for n in (account, *extra_names):
            close = difflib.get_close_matches(norm_name(n), list(roster_by_name), n=2, cutoff=0.85)
            if len(close) == 1:
                return roster_by_name[close[0]], "close name: check"
        return None, ""

    for asg, dirs in groups.items():
        st = settings.get(asg, {})
        if (st.get("skip") or ("yes" if "team" in asg.lower() else "")).lower().startswith("y"):
            settings.setdefault(asg, {"assignment": asg, "skip": "yes"})
            counts["skipped assignments"] += 1
            continue
        # GitHub usernames and names from scores.csv
        users = {}
        for d in dirs:
            if (d / "scores.csv").exists():
                for r in read_csv(d / "scores.csv"):
                    u = (r.get("username") or r.get("github_username") or "").strip()
                    if u:
                        em = (r.get("email") or "").split("@")[0]
                        users[u.lower()] = {"names": [f"{r.get('first_name', '')}{r.get('last_name', '')}",
                                                      f"{r.get('last_name', '')}{r.get('first_name', '')}",
                                                      r.get("roster_identifier", "")],
                                            "id": em if re.fullmatch(r"\d{6,}", em) else None}
        user_info.update(users)
        per_student = collections.defaultdict(list)     # key -> [(path, repo)]
        links = {}
        for d in dirs:
            repos = [r for r in d.iterdir() if r.is_dir() and (r / ".git").exists()]
            repos = [r for r in repos if not is_teacher(r.name)]          # your own accounts: never a student
            prefix = ""
            if len(repos) > 1:
                cp = _os.path.commonprefix([r.name for r in repos])
                prefix = cp[:cp.rfind("-") + 1] if "-" in cp else ""
            for repo in repos:                         # a repo with no notebook still counts (Drive link)
                readme = next((p for p in repo.glob("README*")), None)
                if readme:
                    try:
                        if DRIVE_RE.search(readme.read_text(encoding="utf-8", errors="replace")):
                            links[repo] = True
                    except OSError:
                        pass
            for p in notebooks_in(d):
                if is_template(p):
                    continue
                rel = p.relative_to(d).parts
                repo = d / rel[0] if len(rel) > 1 and (d / rel[0] / ".git").exists() else None
                m = ID_RE.search(p.name) or next((ID_RE.search(x) for x in rel[:-1] if ID_RE.search(x)), None)
                if m:
                    key = ("id", m.group(1))
                elif repo is not None:
                    u = next((u for u in users if repo.name.lower().endswith("-" + u)), None)
                    key = ("github", u or repo.name[len(prefix):])
                elif p.parent.name == "files" and "_" in p.stem:     # collector: 이름_<file>
                    key = ("name", p.stem.split("_")[0])
                elif " - " in p.stem:
                    key = ("name", p.stem.split(" - ")[0].strip())
                elif re.match(r"^[가-힣]{2,4}_", p.stem):
                    key = ("name", p.stem.split("_")[0])
                else:
                    key = ("file", p.stem)
                per_student[key].append((p, repo))
                if key[0] == "name" and p.parent.name == "files":
                    stem_for[p] = clean_stem(p.stem[len(key[1]) + 1:])   # 이름_<file>
            for repo in repos:
                if not any(r == repo for v in per_student.values() for _, r in v):
                    u = next((u for u in users if repo.name.lower().endswith("-" + u)), None)
                    per_student[("github", u or repo.name[len(prefix):])].append((None, repo))

        # analyse, then find template cells per notebook variant
        info = {}
        variants = collections.defaultdict(list)
        for key, items in per_student.items():
            for p, repo in items:
                if p is None:
                    continue
                cells = analyse(p)
                counts["notebooks"] += 1
                if cells is None:
                    counts["unreadable notebooks"] += 1
                    continue
                stem = stem_for.get(p) or clean_stem(p.stem)
                info[p] = cells
                variants[stem].append((key, p))
        template = {}
        for stem, members in variants.items():
            orig = originals.get(stem)
            if orig is None and originals:
                best = difflib.get_close_matches(stem, list(originals), n=1, cutoff=0.6)
                orig = originals[best[0]] if best else None
            if orig is not None:
                template[stem] = {c["src"] for c in orig}
                continue
            n = len({k for k, _ in members})
            if n < 3:
                template[stem] = None                   # too few to tell what is typed
                continue
            seen = collections.Counter()
            for k, p in members:
                for src in {c["src"] for c in info[p]}:
                    seen[src] += 1
            template[stem] = {s for s, c in seen.items() if c >= max(2, math.ceil(0.5 * n))}

        # same Colab run (identical run times) in two students' notebooks
        sig_owner = collections.defaultdict(set)
        for p, cells in info.items():
            ts = tuple(c["ts"] for c in cells if c["ts"])
            if len(ts) >= 3:
                sig_owner[ts].add(next(k for k, items in per_student.items() if any(q == p for q, _ in items)))
        copied = {k for owners in sig_owner.values() if len(owners) > 1 for k in owners}

        due = None
        if st.get("due_date"):
            try:
                due = dt.datetime.fromisoformat(st["due_date"]).replace(tzinfo=KST)
            except ValueError:
                pass
        need_answers = (st.get("need_answers") or ("yes" if a.answers else "no")).lower().startswith("y")
        min_run = float(st.get("min_run") or a.min_run)
        q_found = False

        gathered = {}
        for key, items in per_student.items():
            r = {"first": None, "stopped": False, "notebooks": 0, "code": 0, "run": 0, "errors": 0, "typed": 0, "typed_known": True,
                 "questions": False, "answers": 0, "last": None, "source": "", "link": False}
            # copies of the same notebook (the untouched original next to the student's
            # run copy, "Copy of …"): only the copy with the most cells run counts
            best = {}
            for p, repo in items:
                if p is not None and p in info:
                    k2 = stem_for.get(p) or clean_stem(p.stem)
                    score = sum(c["run"] for c in info[p]) + 0.001 * sum(c["src"] not in (template.get(k2) or ()) for c in info[p])
                    if k2 not in best or score > best[k2][0]:
                        best[k2] = (score, p)
            keep = {p for _, p in best.values()}
            r["copies"] = sum(1 for p, _ in items if p is not None and p in info and p not in keep)
            for p, repo in items:
                if p is not None and p not in keep:
                    p = None
                if repo is not None and links.get(repo):
                    r["link"] = True
                if repo is not None:
                    first, last = git_times(repo)
                    if first and (r["first"] is None or first < r["first"]):
                        r["first"] = first
                    if last and (r["last"] is None or last > r["last"]):
                        r["last"], r["source"] = last, "last commit"
                if p is None or p not in info:
                    continue
                cells = info[p]
                r["notebooks"] += 1
                code = [c for c in cells if c["type"] == "code"]
                # Run All stops at an error (or a stopped training cell): count up to there
                last_run = max((i for i, c in enumerate(code) if c["run"]), default=-1)
                if last_run >= 0 and code[last_run]["error"]:
                    r["stopped"] = True
                    code = code[:last_run + 1]
                r["code"] += len(code)
                r["run"] += sum(c["run"] for c in code)
                r["errors"] += sum(c["error"] for c in code)
                ts = [c["ts"] for c in cells if c["ts"]]
                if ts:
                    t0 = to_kst(ms=min(ts))
                    if t0 and (r["first"] is None or t0 < r["first"]):
                        r["first"] = t0
                    t = to_kst(ms=max(ts))
                    if t and (r["last"] is None or t > r["last"]):
                        r["last"], r["source"] = t, "Colab run"
                tpl = template.get(stem_for.get(p) or clean_stem(p.stem))
                if tpl is None:
                    r["typed_known"] = False
                    continue
                typed_idx = [i for i, c in enumerate(cells) if c["src"] not in tpl]
                r["typed"] += len(typed_idx)
                n = len(cells)
                q_idx = [i for i, c in enumerate(cells) if c["type"] == "markdown" and i >= n * 0.5
                         and QUESTION_RE.search(c["src"])]
                if q_idx:
                    r["questions"] = True
                    r["answers"] += sum(1 for i in typed_idx if i >= q_idx[0])
            # the collector's turn-in times
            if key[0] == "id":
                for d in dirs:
                    sub = d / "_submissions.csv"
                    if sub.exists():
                        for row in read_csv(sub):
                            if row.get("student", "").startswith(key[1]) and row.get("turned_in"):
                                t = to_kst(iso=row["turned_in"])
                                if t and not r["last"]:
                                    r["last"], r["source"] = t, "turned in"
            q_found |= r["questions"]
            gathered[key] = r

        # due date: yours from ipynb_settings.csv, else a guess (the day by which
        # three quarters of the students had started); late = late_days after it
        firsts = sorted(r["first"] for r in gathered.values() if r["first"])
        guessed = False
        if due is None and len(firsts) >= 3:
            due = firsts[min(len(firsts) - 1, int(0.75 * len(firsts)))].replace(hour=23, minute=59)
            guessed = True
        for key, r in gathered.items():
            why = []
            if r["notebooks"] == 0 and not r["link"]:
                mark = NO_SUB; why.append("no notebook")
            elif r["run"] == 0 and not (r["typed_known"] and r["typed"] > 0):
                if r["link"]:
                    mark = FULL; why.append("notebook only as a Drive link in the README: check by hand")
                else:
                    mark = ACCEPTED; why.append("nothing run, nothing typed")
            else:
                if r["code"] and r["run"] / r["code"] < min_run:
                    why.append(f"ran {r['run']} of {r['code']} code cells")
                if need_answers and r["questions"] and r["typed_known"] and r["answers"] == 0:
                    why.append("no answers after the questions (they may be in the Classroom comments)")
                if key in copied:
                    why.append("the same Colab run times as another notebook: outputs probably not from the student's own run")
                limit = due + dt.timedelta(days=a.late_days) if due else None
                # (a guessed due date shows in ipynb_settings.csv; correct it there)
                if late_after and (limit is None or late_after < limit):
                    limit = late_after
                if limit and r["last"] and r["last"] >= limit:
                    why.append(f"{r['source']} {r['last']:%Y-%m-%d}, after {limit:%Y-%m-%d}")
                mark = HALF if why else FULL
                if r["copies"]:
                    why.append(f"{r['copies']} other copy/copies of the notebook ignored")
                if r["stopped"] and mark == FULL:
                    why.append("stopped at an error (counted as run up to there)")
                if r["link"]:
                    why.append("also a Drive link in the README")
            r["mark"], r["why"] = mark, "; ".join(why)
            results[(key, asg)] = r
            keys_seen[key] = True
            counts[mark] += 1
        settings.setdefault(asg, {})
        settings[asg].update({"assignment": asg, "skip": settings[asg].get("skip", "no") or "no",
                              "due_date": settings[asg].get("due_date") or (f"{due:%Y-%m-%d}" if due else ""),
                              "due_date_guessed": "yes" if guessed else (settings[asg].get("due_date_guessed") or "no"),
                              "min_run": settings[asg].get("min_run") or str(a.min_run),
                              "need_answers": settings[asg].get("need_answers") or ("yes" if a.answers and q_found else "no"),
                              "questions_found": "yes" if q_found else "no",
                              "students": str(len(per_student))})
        counts["assignments"] += 1

    # keys -> roster ids
    key_id, how_of = {}, {}
    for key in keys_seen:
        kind, acc = key
        u = user_info.get(acc.lower(), {}) if kind == "github" else {}
        sid, how = match(kind, acc, [n for n in u.get("names", []) if n], u.get("id"))
        key_id[key], how_of[key] = sid, how
        if sid is None:
            unmatched[(kind, acc)] = True
    rows_ids = list(roster_ids)
    extra_keys = [k for k in keys_seen if key_id[k] is None or key_id[k] not in roster_ids]
    asgs = [g for g in groups if any(k[1] == g for k in results)]

    def row_for(sid=None, key=None):
        if sid is not None:
            ks = [k for k in keys_seen if key_id[k] == sid]
            return sid, names.get(sid, ""), ",".join(k[1] for k in ks if k[0] != "id"), ks
        return key_id[key] or "", "", key[1], [key]

    table = [row_for(sid=s) for s in rows_ids] + [row_for(key=k) for k in extra_keys]
    with open(root / "ipynb_marks.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "account"] + asgs + ["points", "note"])
        for sid, nm, acc, ks in table:
            marks = []
            for g in asgs:
                rs = [results[(k, g)] for k in ks if (k, g) in results]
                best = max((r["mark"] for r in rs), key=lambda m: RANK[m], default=NO_SUB)
                marks.append(best)
            note = "not on the roster" if roster_ids and (not sid or sid not in roster_ids) else \
                   "; ".join(sorted({how_of[k] for k in ks if how_of.get(k)}))
            w.writerow([sid, nm, acc] + marks + [sum(POINTS[m] for m in marks), note])
    with open(root / "ipynb_notes.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "account", "assignment", "mark", "notebooks", "code cells run", "errors",
                    "cells typed", "answers", "last activity", "from", "why"])
        for sid, nm, acc, ks in table:
            for g in asgs:
                for k in ks:
                    r = results.get((k, g))
                    if r:
                        w.writerow([sid, nm, k[1] if k[0] != "id" else "", g, r["mark"], r["notebooks"],
                                    f"{r['run']}/{r['code']}", r["errors"],
                                    r["typed"] if r["typed_known"] else "?", r["answers"] if r["questions"] else "",
                                    f"{r['last']:%Y-%m-%d %H:%M}" if r["last"] else "", r["source"], r["why"]])
    with open(settings_path, "w", newline="", encoding="utf-8-sig") as f:
        cols = ["assignment", "skip", "due_date", "due_date_guessed", "min_run", "need_answers", "questions_found", "students"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for g in groups:
            if g in settings:
                w.writerow({c: settings[g].get(c, "") for c in cols})
    old = {(r.get("kind", ""), r.get("account", "").lower()): r for r in read_csv(fixes_path)} if fixes_path.exists() else {}
    with open(fixes_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["kind", "account", "id"])
        for (kind, acc), r in old.items():
            w.writerow([kind, r.get("account", acc), r.get("id", "")])
        for kind, acc in unmatched:
            if (kind, acc.lower()) not in old:
                w.writerow([kind, acc, ""])

    n_students = len(table)
    print(f"Roster: {roster_path.name if roster_path else 'none'} ({len(roster)} students)")
    print(f"{counts['assignments']} assignments ({counts['skipped assignments']} skipped), "
          f"{counts['notebooks']} notebooks, {n_students} students in the table")
    print(f"Marks: {counts[FULL]} {FULL}  {counts[HALF]} {HALF}  {counts[ACCEPTED]} {ACCEPTED}  {counts[NO_SUB]} {NO_SUB}")
    if unmatched:
        print(f"{len(unmatched)} accounts or names matched no one: fill in account_fixes.csv and run again")
    if counts["unreadable notebooks"]:
        print(f"{counts['unreadable notebooks']} notebooks could not be read (listed as not run)")
    print(f"Wrote ipynb_marks.csv, ipynb_notes.csv, ipynb_settings.csv, account_fixes.csv in {root}")
    rec = record_run("ipynb_homework_check", near=root, assignments=counts["assignments"], students=n_students,
                     notebooks=counts["notebooks"], marks={FULL: counts[FULL], HALF: counts[HALF], ACCEPTED: counts[ACCEPTED], NO_SUB: counts[NO_SUB]})
    if rec:
        print(f"Run statistics added to {rec}")


if __name__ == "__main__":
    main()
