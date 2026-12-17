"""Make a small, completely made-up class so you can try the ainedu.org tools safely.

    python make_demo_data.py            writes to ./ainedu-demo
    python make_demo_data.py FOLDER     writes to FOLDER

Nothing here is a real student. Every name starts with "demo-".
Then point the tools at it:   set AINEDU_PRIVATE=<FOLDER>/private   (Windows)
                           export AINEDU_PRIVATE=<FOLDER>/private   (Mac, Linux)
Python 3.9 or later. Git is needed only for the repo_stats example, openpyxl only for the attendance example.
"""
import csv, json, os, random, shutil, subprocess, sys
from pathlib import Path

random.seed(7)
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "ainedu-demo").resolve()
MARK = ROOT / ".ainedu-demo"
if ROOT.exists() and any(ROOT.iterdir()) and not MARK.exists():
    sys.exit(f"{ROOT} already has files in it. Choose an empty folder.")
if ROOT.exists():
    def _writable(fn, path, _):          # git marks its files read-only on Windows
        os.chmod(path, 0o700); fn(path)
    shutil.rmtree(ROOT, onerror=_writable)

TEACHER = "demo-teacher"
STUDENTS = ["demo-aspen", "demo-birch", "demo-cedar", "demo-elm", "demo-fir", "demo-hazel", "demo-maple", "demo-oak"]


def put(path, text=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


ROOT.mkdir(parents=True, exist_ok=True)
put(MARK)

# 1. One repo per assignment -------------------------------------------------
weekly = ROOT / "weekly"
FILES = {"1-hello": ["README.md", "hello.c"],
         "2-loops": ["README.md", "count.c", "table.c", "guess.c"],
         "3-arrays": ["README.md", "sum.c", "sort.c", "search.c", "notes.md"],
         "10-project": ["README.md", "main.c", "menu.c", "data.c", "report.md"]}
KEEP = {"demo-aspen": [1, 1, 1, 1], "demo-birch": [1, 1, .8, 1], "demo-cedar": [1, .5, .6, 0], "demo-elm": [1, 1, 1, .6],
        "demo-fir": [1, None, .4, None], "demo-hazel": [1, 1, 1, 1], "demo-maple": [.5, .75, 1, .8], "demo-oak": [1, 1, None, .4]}
for n, (slug, files) in enumerate(FILES.items()):
    base = weekly / f"{slug}-submissions"
    for f in files:
        put(base / f"{slug}-{TEACHER}" / f, f"// {f}\n")
    for s in STUDENTS:
        k = KEEP[s][n]
        if k is None:
            continue
        repo = base / f"{slug}-{s}"
        repo.mkdir(parents=True, exist_ok=True)
        for f in files[: round(len(files) * k)]:
            put(repo / f, f"// {f} by {s}\n")
put(weekly / "2-loops-submissions" / "2-loops-demo-ceder" / "README.md", "wrong account")   # a typo to find

# 2. One repo per student for the whole semester ------------------------------
semester = ROOT / "semester" / "db-exercises-submissions"
DONE = dict(zip(STUDENTS, [12, 11, 7, 12, 3, 10, 12, 8]))
for s in STUDENTS:
    for c in range(1, DONE[s] + 1):
        put(semester / f"db-exercises-{s}" / f"ch{c:02d}.sql", f"-- chapter {c}\nSELECT {c};\n")
    put(semester / f"db-exercises-{s}" / "README.md", f"# Exercises by {s}\n")

# 3. Links in a README --------------------------------------------------------
links = ROOT / "links"
for i, s in enumerate(STUDENTS):
    urls = "\n".join(f"- https://example.com/{s}/{k}" for k in range([3, 3, 1, 4, 0, 3, 2, 3][i]))
    put(links / f"hw1-{s}" / ("README.md" if s != "demo-oak" else "notes.txt"), f"# Homework 1\n{urls}\n")

# 4. Python programs to run ---------------------------------------------------
runs = ROOT / "python-midterm"
GOOD = "from sensor import read\nprint('Temperature:', read())\n"
MAIN = {"demo-aspen": GOOD, "demo-birch": GOOD, "demo-cedar": "from sensor import raed\n", "demo-elm": GOOD,
        "demo-fir": None, "demo-hazel": "while True:\n    pass\n", "demo-maple": "print(1/0)\n", "demo-oak": GOOD}
for s, code in MAIN.items():
    put(runs / s / "midterm" / "sensor.py", "def read():\n    return 21.5\n")
    if code:
        put(runs / s / "midterm" / "main.py", code)

# 5. PHP files and a reference solution ---------------------------------------
php = ROOT / "php" / "7-php-midterm-submissions"
HEAD = "<?php session_start(); ?>\n<!DOCTYPE html>\n<html>\n<head><title><?php echo $title; ?></title></head>\n<body>\n<nav><a href='index.php'>Home</a></nav>\n"
FOOT = "<footer><p>&copy; <?php echo date('Y'); ?> Demo</p></footer>\n</body>\n</html>\n"
INDEX = "<?php\n$title = 'Books';\nrequire 'header.php';\n$books = ['A', 'B', 'C'];\nforeach ($books as $b) {\n  echo \"<li>$b</li>\";\n}\nrequire 'footer.php';\n?>\n"
for s, k in {TEACHER: 3, "demo-aspen": 3, "demo-birch": 3, "demo-cedar": 2, "demo-elm": 3, "demo-hazel": 3, "demo-maple": 1}.items():
    repo = php / f"7-php-midterm-{s}"
    body = INDEX if s != "demo-elm" else "<?php\n$list = ['A','B','C'];\nfor ($i=0; $i<count($list); $i++) print '<li>'.$list[$i].'</li>';\n?>\n"
    for name, text in [("header.php", HEAD), ("footer.php", FOOT), ("index.php", body)][:k]:
        put(repo / name, text)
    put(repo / "README.md", "# Midterm\n")

# 6. QR attendance log (times are UTC, class starts 09:00 in Korea) ------------
private = ROOT / "private"
IDS = [f"2099{i:04d}" for i in range(1, 9)]
rows = []
for day in ["2026-09-02", "2026-09-09", "2026-09-16", "2026-09-23"]:
    for i, sid in enumerate(IDS):
        r = random.random()
        if r < .12:
            continue
        minute = random.randint(20, 35) if r < .25 else random.randint(0, 12)
        times = [minute] + ([minute + 1] if (i, day) == (2, "2026-09-09") else [])
        for m in times:
            rows.append([f"{day}T00:{m:02d}:00Z", "Demo Circuits", STUDENTS[i], sid, "Yes", "", "S" + day[-2:]])
private.mkdir(parents=True, exist_ok=True)
with open(private / "attendance_export.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Time", "Class", "Name", "Student ID", "Submitted", "Feedback", "Session ID"])
    w.writerows(rows)

# 7. A team repo with eight weeks of history -----------------------------------
team = ROOT / "team-repo"
if shutil.which("git"):
    team.mkdir()
    git = lambda *a, **e: subprocess.run(["git", "-C", str(team), *a], check=True, capture_output=True, env={**os.environ, **e})
    git("init", "-q")
    n = 0
    put(team / "AI_LOG.md", "# AI_LOG\n" + "".join(
        f"- 2026-{9 + d // 30:02d}-{d % 30 + 1:02d} {task} with {tool}\n" for d, (task, tool) in zip(range(0, 54, 4), [
            ("planning the schema", "Claude"), ("code generation for login", "Claude"), ("debugging the import", "ChatGPT"),
            ("writing tests", "Claude"), ("code generation for search", "Copilot"), ("debugging dates", "Claude"),
            ("documentation of the API", "ChatGPT"), ("writing tests", "Claude"), ("code generation for export", "Claude"),
            ("debugging a join", "Claude"), ("refactoring the menu", "Copilot"), ("documentation in the README", "Claude"), ("writing tests", "ChatGPT")])))
    for week in range(8):
        for k in range([3, 5, 2, 6, 7, 4, 8, 5][week]):
            n += 1
            who = ["demo-aspen", "demo-birch", "demo-cedar"][n % 3]
            month, day = divmod(7 * week + k % 5, 30)
            date = f"2026-{9 + month:02d}-{day + 1:02d}"
            put(team / f"src/part{n % 6}.py", "".join(f"x{j} = {random.randint(0, 99)}\n" for j in range(random.randint(8, 60))))
            git("add", "-A")
            msg = f"Add part {n}" + ("\n\nCo-Authored-By: Claude <noreply@example.com>" if n % 3 == 0 else "")
            git("-c", f"user.name={who}", "-c", f"user.email={who}@example.com", "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty",
                "-m", msg, GIT_AUTHOR_DATE=f"{date}T12:00:00", GIT_COMMITTER_DATE=f"{date}T12:00:00")

# 8. Settings for every tool ---------------------------------------------------
p = lambda x: x.as_posix()
config = {
    "classroom_grader": {"teacher_github": TEACHER, "clone_logs_glob": p(ROOT / "log-*.txt"),
                         "classes": {"DEMO": {"root": p(weekly), "students": STUDENTS}}},
    "repo_file_counter": {"teacher_github": TEACHER, "root": p(weekly)},
    "repo_file_scanner": {"teacher_github": TEACHER, "collections_root": p(semester.parent), "repos_root": p(semester),
                          "slugs": ["db-exercises"], "students": [],
                          "master_files": [f"ch{c:02d}*" for c in range(1, 13)] + ["README.md"]},
    "directory_tree": {"root": p(weekly / "2-loops-submissions")},
    "readme_url_counter": {"teacher_github": TEACHER, "root": p(links), "slug": "hw1"},
    "python_run_checker": {"root": p(runs)},
    "source_files_per_assignment": {"root": p(weekly), "extension": ".c"},
    "php_grader": {"teacher_github": TEACHER, "roster_tsv": "php_roster.tsv", "mode": "midterm",
                   "midterm_folder": p(php), "final_folder": p(php)},
    "attendance": {"csv": "attendance_export.csv", "late_minutes": 15,
                   "classes": [{"slug": "DEMO", "name": "Demo Circuits", "csv_class": "Demo Circuits", "start_hour": 9, "students": IDS}]},
}
put(private / "config.json", json.dumps(config, indent=2))
put(private / "php_roster.tsv", "\n".join(f"{s}\t{i}" for s, i in zip(STUDENTS, IDS)) + "\n")
# 9. Attendance: your file and a system export, with planted differences --------
try:
    import openpyxl
except ImportError:
    openpyxl = None
    print("Skipped the attendance example: pip install openpyxl")
if openpyxl:
    att = ROOT / "attendance"; att.mkdir(exist_ok=True)
    days = ["09-01", "09-08", "09-15", "09-22", "09-29", "10-06", "10-13"]
    roster = list(zip(STUDENTS, [f"2099{n:04d}" for n in range(101, 109)]))
    mine = {s: ["."] * 7 for s in STUDENTS}
    system = {s: ["······"] * 7 for s in STUDENTS}
    for s, k in [("demo-maple", 1), ("demo-maple", 2), ("demo-oak", 4), ("demo-aspen", 6), ("demo-elm", 6), ("demo-oak", 6)]:
        mine[s][k] = "/"; system[s][k] = "//////"            # real absences, the same on both sides
    mine["demo-birch"][1] = "e"; system["demo-birch"][1] = "//////"    # excuse only in your file
    mine["demo-cedar"][2] = "/"                                         # you: absent, system: present
    mine["demo-elm"][3] = ""; system["demo-elm"][3] = "X·····"          # your file is blank
    mine["demo-fir"][4] = "x"; system["demo-fir"][4] = "      "         # the system is blank
    system["demo-hazel"][5] = "○○○○○○"                                  # excuse only in the system
    system["demo-maple"][3] = "··////"                                  # left at the break
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "attendance"
    ws.append(["Department", "Demo Engineering", "Section", 1]); ws.append(["Course", "Demo Circuits"])
    ws.append(["Marks", "·:present  X:late  /:absent  ○:excused"])
    ws.append(["No", "학번", "성명", "Dept"] + [f"{d[:2]}/{d[3:]} (Tue) {p}" for d in days for p in (1, 1, 2, 2, 3, 3)])
    for n, (s, i) in enumerate(roster + [("demo-pine", "20990109")], 1):
        ws.append([n, i, s, "Demo Engineering"] + [c if c != " " else None for k in range(7) for c in system.get(s, ["······"] * 7)[k]])
    wb.save(att / "system export - Demo Circuits.xlsx")
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "my marks"
    ws.append(["No", "학번", "성명"] + days[:6] + [None, None])    # the last column has no date: the tool works it out
    for n, (s, i) in enumerate(roster, 1):
        ws.append([n, i, s] + [m or None for m in mine[s][:6]] + [None, mine[s][6]])
    wb.save(att / "my attendance - Demo Circuits.xlsx")
    put(att / "attendance_classes.json", json.dumps({"year": 2026, "classes": [
        {"name": "Demo-Circuits", "mine": "my attendance - Demo Circuits.xlsx",
         "system": "system export - Demo Circuits.xlsx", "system_format": "six_cells", "truth": "mine"}]}, indent=2))

print(f"Made-up class written to {ROOT}\nSet AINEDU_PRIVATE to {private}")
