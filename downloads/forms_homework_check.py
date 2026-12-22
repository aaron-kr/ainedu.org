"""Google Forms homework check: who submitted each quiz, and when.

The quizzes are study guides, so only completion counts:

    o   submitted                                   (2 points)
    ~   the student's last submission scored half or less,
        or their first submission came 30+ days after the due date   (1 point)
    \\   nothing submitted                           (0 points)

Usage
    python forms_homework_check.py "<folder of Forms response .xlsx files>"
           [--roster attendance.csv] [--since 2026-09-01] [--late-days 30]

Input: the "(Responses)" spreadsheets downloaded from Google Forms (xlsx or csv),
one per quiz. Each needs a Timestamp column, a Score column and a student-number
column ("Student Num", "Student number", "Student Num, Name", "학번" ...).

Roster: a CSV/XLSX with an `id` (학번) column and optionally `name`. If --roster is
left out, the newest attendance_*.csv next to the folder is used. Output rows follow
the roster order, so a column can be pasted straight into the gradebook.

Output, written into the same folder:
    homework_marks.csv   one row per student: o / ~ / \\ per quiz, then points
    homework_notes.csv   why each ~ was given, submissions that matched no student,
                         students who submitted nothing at all
    id_fixes.csv         what students typed that matched no one, with an empty id
                         column: fill in the 학번 once, and later runs use it
    quiz_settings.csv    per quiz: max points (counted from the question columns)
                         and due date (guessed from when most students submitted).
                         Fix any wrong value and run again: your values are kept.

The console shows counts only, never names.
"""
import argparse
import csv
import datetime as dt
import re
import statistics
import sys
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

NO_SUB, HALF, FULL = "\\", "~", "o"
POINTS = {FULL: 2, HALF: 1, NO_SUB: 0}
ID_RE = re.compile(r"(?<!\d)(\d{8,10})(?!\d)")


# ── reading ──────────────────────────────────────────────────────────────────
def read_table(path: Path):
    if path.suffix.lower() == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
    else:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        rows = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
    rows = [r for r in rows if r and any(v not in (None, "") for v in r)]
    return ([str(h or "").strip() for h in rows[0]], rows[1:]) if rows else ([], [])


def find_col(headers, *words):
    for i, h in enumerate(headers):
        low = h.lower()
        if any(w in low for w in words):
            return i
    return None


def to_time(v):
    if isinstance(v, dt.datetime):
        return v
    s = str(v or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M:%S", "%Y. %m. %d %p %I:%M:%S", "%Y/%m/%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            pass
    s = s.replace("오전", "AM").replace("오후", "PM")
    for fmt in ("%Y. %m. %d %p %I:%M:%S",):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def to_score(v):
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"\s*([\d.]+)\s*(?:/\s*([\d.]+))?", str(v or ""))
    return float(m.group(1)) if m else None


def to_id(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    m = ID_RE.search(str(v or ""))
    return m.group(1) if m else None


def close_ids(typed, roster_ids):
    """Roster ids one typo away: one wrong digit, or two neighbouring digits swapped."""
    out = []
    for r in roster_ids:
        if len(r) != len(typed):
            continue
        diff = [i for i, (x, y) in enumerate(zip(typed, r)) if x != y]
        if len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1
                              and typed[diff[0]] == r[diff[1]] and typed[diff[1]] == r[diff[0]]):
            out.append(r)
    return out


def resolve(id_cell, name_cell, roster_ids, roster_by_name):
    """Return (student id or None, how it was matched)."""
    texts = [id_cell, name_cell]
    for v in texts:                      # the number, even if typed in the Name box
        sid = to_id(v)
        if sid and (not roster_ids or sid in roster_ids):
            return sid, "id"
    typed_name = norm_name(re.sub(r"\d", "", f"{name_cell or ''} {id_cell if not to_id(id_cell) else ''}"))
    if typed_name and typed_name in roster_by_name:
        return roster_by_name[typed_name], "name"
    for v in texts:
        sid = to_id(v)
        if sid:
            near = close_ids(sid, roster_ids)
            if len(near) == 1:
                return near[0], f"close id (typed {sid})"
    if typed_name:
        import difflib
        hits = difflib.get_close_matches(typed_name, list(roster_by_name), n=2, cutoff=0.85)
        if len(hits) == 1:
            return roster_by_name[hits[0]], "close name"
    return None, ""


def norm_name(s):
    return re.sub(r"[\s\-_.,()]", "", str(s or "")).lower()


def quiz_label(path: Path):
    name = re.sub(r"\s*\(Responses\)|\s*\(응답\)", "", path.stem).strip()
    return name


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def read_roster(path: Path):
    headers, rows = read_table(path)
    i_id = find_col(headers, "id", "학번", "student num", "student number")
    i_name = find_col(headers, "name", "이름", "성명")
    if i_id is None:
        sys.exit(f"No id / 학번 column in {path.name}")
    roster = []
    for r in rows:
        sid = to_id(r[i_id])
        if sid and sid not in {s for s, _ in roster}:
            roster.append((sid, str(r[i_name]).strip() if i_name is not None and r[i_name] else ""))
    return roster


# ── settings file the user can correct ──────────────────────────────────────
def load_settings(path: Path):
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["quiz"]: r for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--roster")
    ap.add_argument("--since", default="2026-09-01", help="ignore submissions before this day (earlier terms)")
    ap.add_argument("--late-days", type=int, default=30)
    ap.add_argument("--half", type=float, default=0.5, help="a last score at or below this share of the maximum gets ~")
    a = ap.parse_args()

    folder = Path(a.folder)
    since = dt.datetime.fromisoformat(a.since)
    roster_path = Path(a.roster) if a.roster else None
    if roster_path is None:
        found = sorted(folder.parent.glob("attendance_*.csv"), key=lambda p: p.stat().st_mtime)
        roster_path = found[-1] if found else None
    roster = read_roster(roster_path) if roster_path else []
    roster_ids = {s for s, _ in roster}
    roster_by_name = {norm_name(n): s for s, n in roster if n}
    print(f"Roster: {roster_path.name if roster_path else 'none'} ({len(roster)} students)")

    settings_path = folder / "quiz_settings.csv"
    settings = load_settings(settings_path)
    fixes_path = folder / "id_fixes.csv"
    fixes = {}
    if fixes_path.exists():
        with open(fixes_path, encoding="utf-8-sig", newline="") as f:
            fixes = {r["typed"]: to_id(r.get("id")) for r in csv.DictReader(f)}
    new_unmatched = {}
    files = sorted([p for p in folder.iterdir() if p.suffix.lower() in (".xlsx", ".csv")
                    and p.name not in ("homework_marks.csv", "homework_notes.csv", "quiz_settings.csv", "id_fixes.csv")
                    and not p.name.startswith("~$")], key=lambda p: natural_key(quiz_label(p)))

    quizzes, subs, notes, new_settings = [], {}, [], []
    for p in files:
        q = quiz_label(p)
        headers, rows = read_table(p)
        i_t = find_col(headers, "timestamp", "타임스탬프")
        i_s = find_col(headers, "score", "점수")
        i_id = find_col(headers, "student num", "student number", "student no", "학번", "student id")
        i_nm = find_col(headers, "name", "이름")
        if i_nm == i_id:
            i_nm = None
        if None in (i_t, i_s, i_id):
            print(f"  skipped {p.name}: no Timestamp / Score / student-number column")
            continue
        meta = {c for c in (i_t, i_s, i_id, i_nm) if c is not None}
        meta |= {i for i, h in enumerate(headers) if "email" in h.lower() or "이메일" in h}
        n_questions = len([i for i in range(len(headers)) if i not in meta])

        per = {}
        unmatched = 0
        for r in rows:
            t = to_time(r[i_t]) if i_t < len(r) else None
            if not t or t < since:
                continue
            name_cell = r[i_nm] if i_nm is not None and i_nm < len(r) else None
            typed = f"{str(r[i_id]).strip()} {str(name_cell or '').strip()}".strip()
            if fixes.get(typed):
                sid, how = fixes[typed], "id"          # your own fix in id_fixes.csv
            else:
                sid, how = resolve(r[i_id], name_cell, roster_ids, roster_by_name)
            if sid and how not in ("id", "name"):
                notes.append([q, sid, f"matched by {how}: please check",
                              f"typed: {str(r[i_id]).strip()} {str(name_cell or '').strip()}".strip(),
                              t.strftime("%Y-%m-%d %H:%M")])
            if not sid:
                unmatched += 1
                new_unmatched.setdefault(typed, []).append(q)
                notes.append([q, "", "matched no student on the roster: add the 학번 in id_fixes.csv",
                              f"typed: {typed}", t.strftime("%Y-%m-%d %H:%M")])
                continue
            per.setdefault(sid, []).append((t, to_score(r[i_s])))
        for v in per.values():
            v.sort()

        firsts = sorted(v[0][0] for v in per.values())
        guess_due = firsts[int(0.75 * (len(firsts) - 1))].date() if firsts else since.date()
        old = settings.get(q, {})
        max_pts = float(old.get("max_points") or n_questions or 10)
        due = dt.date.fromisoformat(old["due_date"]) if old.get("due_date") else guess_due
        new_settings.append({"quiz": q, "max_points": f"{max_pts:g}", "due_date": due.isoformat(),
                             "due_date_guessed": old.get("due_date_guessed", "yes") if old.get("due_date") else "yes",
                             "submissions_since": len(per)})
        quizzes.append(q)
        subs[q] = (per, max_pts, due)
        print(f"  {q[:40]:<40} {len(per):>3} students, max {max_pts:g}, due {due}, unmatched rows {unmatched}")

    # ── marks ──
    all_ids = [s for s, _ in roster] + sorted({s for q in quizzes for s in subs[q][0]} - roster_ids)
    names = dict(roster)
    marks_rows, counts = [], {FULL: 0, HALF: 0, NO_SUB: 0}
    for sid in all_ids:
        row = [sid, names.get(sid, "(not on roster)")]
        for q in quizzes:
            per, max_pts, due = subs[q]
            if sid not in per:
                m = NO_SUB
            else:
                first_t, last_score = per[sid][0][0], per[sid][-1][1]
                late = (first_t.date() - due).days
                low = last_score is not None and last_score <= a.half * max_pts
                m = HALF if (low or late >= a.late_days) else FULL
                if m == HALF:
                    why = []
                    if low:
                        why.append(f"last score {last_score:g}/{max_pts:g}")
                    if late >= a.late_days:
                        why.append(f"first submitted {late} days after {due}")
                    notes.append([q, sid, "half credit", "; ".join(why), per[sid][-1][0].strftime("%Y-%m-%d %H:%M")])
            counts[m] += 1
            row.append(m)
        row.append(sum(POINTS[x] for x in row[2:]))
        marks_rows.append(row)
        if quizzes and all(x == NO_SUB for x in row[2:-1]):
            notes.append(["(all quizzes)", sid, "submitted nothing", names.get(sid, ""), ""])

    with open(folder / "homework_marks.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "name"] + quizzes + [f"points (/{2 * len(quizzes)})"])
        w.writerows(marks_rows)
    with open(folder / "homework_notes.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["quiz", "id", "note", "detail", "time"])
        w.writerows(notes)
    with open(settings_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["quiz", "max_points", "due_date", "due_date_guessed", "submissions_since"])
        w.writeheader()
        w.writerows(new_settings)

    # id_fixes.csv: every typed value that matched no one, with an empty id to fill in
    rows_fix = [{"typed": k, "id": v or "", "quizzes": ""} for k, v in fixes.items()]
    rows_fix += [{"typed": k, "id": "", "quizzes": "; ".join(v)} for k, v in new_unmatched.items() if k not in fixes]
    if rows_fix:
        with open(fixes_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["typed", "id", "quizzes"])
            w.writeheader()
            w.writerows(rows_fix)

    nothing = sum(1 for n in notes if n[2] == "submitted nothing")
    unm = sum(1 for n in notes if n[2].startswith("matched no"))
    close = sum(1 for n in notes if n[2].startswith("matched by"))
    off = len(all_ids) - len(roster)
    print(f"\n{len(quizzes)} quizzes: {counts[FULL]} o, {counts[HALF]} ~, {counts[NO_SUB]} \\")
    print(f"{nothing} students submitted nothing; {unm} submissions matched no one; "
          f"{close} matched by a close id/name (check them in homework_notes.csv); {off} submitters not on the roster")
    print(f"Wrote homework_marks.csv, homework_notes.csv, quiz_settings.csv in {folder}")
    if new_unmatched:
        print(f"{len(new_unmatched)} typed values matched no one: fill in their 학번 in id_fixes.csv and run again.")
    if any(s["due_date_guessed"] == "yes" for s in new_settings):
        print("Due dates are guesses: check quiz_settings.csv, set the real dates, change 'yes' to 'no', and run again.")
    rec = record_run("forms_homework_check", near=folder, quizzes=len(quizzes), students=len(roster),
                     marks={FULL: counts[FULL], HALF: counts[HALF], NO_SUB: counts[NO_SUB]},
                     unmatched_submissions=unm, submitted_nothing=nothing)
    if rec:
        print(f"Run statistics added to {rec}")


if __name__ == "__main__":
    main()
