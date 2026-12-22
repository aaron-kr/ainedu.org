"""Pictures for the grade check and team project check pages, from real runs on made-up data.

    python scripts/shot_grades.py WORK

grade check:   32 made-up students (scores.csv) -> downloads/grade_check.py -> assets/img/shots/grade-check.webp
project check: 4 made-up team repos (git) + made-up talk ratings -> downloads/project_check.py
               -> assets/img/shots/project-check.webp
Needs Pillow, Git and Google Chrome.
"""
import csv, html, json, os, random, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

SITE = Path(__file__).resolve().parent.parent
DL = SITE / "downloads"
W = Path(sys.argv[1]).resolve()
if W.exists(): shutil.rmtree(W, ignore_errors=True)
W.mkdir(parents=True)
env = dict(os.environ, PYTHONIOENCODING="utf-8", AINEDU_STATS="off")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
FONTS = "<link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
BASE = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:40px 44px;overflow:hidden}"
        ".w0{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:670px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
        ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
        ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
        "table{border-collapse:collapse;font:14px Inter;width:100%}th{background:#fffbeb;color:#92400e;font-size:12.5px;font-weight:600}small{font-weight:400;color:#b45309}"
        "th,td{padding:9px 8px;border-bottom:1px solid #e4e4e7;text-align:center}td:first-child,th:first-child{text-align:left;padding-left:18px}"
        ".k{padding:12px 22px;color:#52525b;font-size:14px;line-height:1.55}")

def shoot(name, body, css):
    f = W / f"{name}.html"; png = W / f"{name}.png"
    f.write_text(f"<!doctype html><meta charset=utf-8>{FONTS}<style>{BASE}{css}</style>{body}", encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={W / 'chr'}",
                    "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()], capture_output=True, timeout=90)
    Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / f"assets/img/shots/{name}.webp", quality=84, method=6)

# ---------------------------------------------------------------- grade check
random.seed(7)
rows = []
for i in range(32):
    base = random.gauss(76, 11)
    hw = max(0, min(100, base + random.gauss(0, 8))); att = max(40, min(100, base + 12 + random.gauss(0, 6)))
    mid = max(0, min(100, base + random.gauss(0, 9))); fin = max(0, min(100, base + random.gauss(0, 9)))
    rows.append({"id": f"2099{1000 + i}", "HW": hw, "Att": att, "Mid": mid, "Fin": fin, "Abs": round((100 - att) / 100 * 45 / 2)})
rows[3].update(HW=38, Att=62, Abs=12, Mid=98, Fin=55)      # skips class, aces the midterm, then drops
rows[9].update(HW=45, Att=70, Abs=9, Mid=61, Fin=97)       # far above own coursework on the final
rows[17].update(Mid=24, Fin=30, HW=20, Att=48, Abs=14)
for r in rows:
    r["Total"] = round(.2 * r["Att"] + .2 * r["HW"] + .3 * r["Mid"] + .3 * r["Fin"], 1)
    r["Grade"] = next(g for g, c in [("A+", 95), ("A0", 90), ("B+", 85), ("B0", 80), ("C+", 75), ("C0", 70), ("D+", 65), ("D0", 60), ("F", 0)] if r["Total"] >= c)
with open(W / "scores.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader()
    for r in rows: w.writerow({k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()})
r = subprocess.run([sys.executable, str(DL / "grade_check.py"), str(W / "scores.csv"), "--total", "Total", "--tests", "Mid,Fin", "--abs", "Abs",
                    "--hours", "45", "--hw", "HW", "--att", "Att", "--out", str(W / "gc")], env=env, capture_output=True, text=True, encoding="utf-8")
print(r.stdout or r.stderr)
md = next((W / "gc").glob("grade_check_*.md")).read_text(encoding="utf-8")
hist = re.search(r"```\n(.*?)```", md, re.S).group(1).strip().splitlines()
flags = re.findall(r"^\| (2099\d+) \| ([^|]+) \| ([^|]+) \|$", md, re.M)
lines = [l for l in r.stdout.splitlines() if l.startswith("==") or l.strip().startswith(("grades", "Mid", "Fin", "note"))]
bars = "".join(f"<div class=h><span>{html.escape(l[:7])}</span><b style='width:{l.count('#') * 9}px'></b><em>{l.split()[-1]}</em></div>" for l in hist if l.split()[-1] != "0" or True)
stats = "".join(f"<p>{html.escape(l.strip().replace('== scores: ', ''))}</p>" for l in lines)
ft = "".join(f"<tr><td>{s}</td><td>{html.escape(f.strip())}</td><td class=n>{html.escape(why.strip())}</td></tr>" for s, f, why in flags[:6])
shoot("grade-check", f"<div class=w0><div class=b><i></i>Grade check · scores.csv<span>Real output · made-up class</span></div>"
      f"<div class=g><div class=l><h3>Totals</h3>{bars}<div class=s>{stats}</div></div>"
      f"<div class=r><h3>To look at again (never proof)</h3><table><tr><th>Student</th><th>Flag</th><th class=n>Why</th></tr>{ft}</table></div></div></div>",
      ".g{display:flex;gap:18px;padding:16px 18px}.l{width:430px}.r{flex:1}h3{font:600 16px 'Space Grotesk';margin:4px 0 10px;color:#18181b}"
      ".h{display:flex;align-items:center;gap:8px;font:13px 'IBM Plex Mono',monospace;color:#3f3f46;height:24px}.h span{width:58px}.h b{height:15px;background:#9b65ff;border-radius:3px}"
      ".h em{font-style:normal;color:#71717a}.s{margin-top:12px;font-size:12.5px;color:#3f3f46;line-height:1.5}.s p{margin:3px 0}"
      "td.n,th.n{text-align:left;font-size:12.5px;color:#3f3f46}td{font-size:13px}")

# ---------------------------------------------------------------- project check
R = W / "repos"; R.mkdir()
NB = lambda src, out=True: json.dumps({"cells": [{"cell_type": "code", "source": [s], "outputs": [{"output_type": "stream", "text": ["ok"]}] if out else [],
                                                   "metadata": {}, "execution_count": 1} for s in src], "metadata": {}, "nbformat": 4, "nbformat_minor": 5})
def team(n, files, authors):
    d = R / f"ml-project-group-{n}"; d.mkdir()
    for rel, text in files.items():
        p = d / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(d)]); k = 0
    for a in authors:
        k += 1; (d / f".k{k}").write_text(str(k))
        subprocess.run(["git", "-C", str(d), "add", "-A"]); subprocess.run(["git", "-C", str(d), "-c", f"user.name={a}", "-c", f"user.email={a}@example.com", "commit", "-qm", f"work {k}"])
readme = "# Team project\n" + "\n".join(f"We predict bike rentals, step {i}." for i in range(8))
eda = NB(["df.describe()", "df.info()", "df.corr()", "sns.heatmap(df.corr())"])
full = {"README.md": readme, "Proposal.md": "제안서\n" + "x " * 400, "Notebooks/01_eda.ipynb": eda,
        "Notebooks/02_first_training.ipynb": NB(["RandomForestClassifier().fit(X, y)", "LogisticRegression().fit(X, y)", "score"]),
        "Notebooks/03_features_tuning.ipynb": NB(["StandardScaler()", "SelectKBest(k=5)", "feature_importances_"]),
        "Notebooks/04_final_tuning.ipynb": NB(["GridSearchCV(model, grid)", "cross_val_score(model, X, y)", "best"]),
        "Reports/report.md": "역할 분담 / roles: data, model, report\n" + "분석 결과 " * 800, "Reports/final_presentation.pdf": "%PDF-1.4 demo"}
team(1, dict(full, **{"app.py": "import streamlit as st"}), ["ana", "ben", "cho"])
team(2, {k: v for k, v in full.items() if "03_" not in k} | {"Notebooks/04_final_tuning.ipynb": NB(["GridSearchCV(m, g)", "x", "y"], out=False)}, ["dae", "eun"])
team(3, {"README.md": "0-ml-team-projects\n", "Notebooks/main.ipynb": NB(["df.describe()", "df.info()", "RandomForestClassifier().fit(X,y)", "StandardScaler()"]),
         "report.md": "보고서 " * 900, "slides.pdf": "%PDF-1.4"}, ["fay", "gus"])
team(4, {"README.md": readme + "\nSlides: https://docs.google.com/presentation/d/demo", "제안서.md": "제안서 " * 300}, ["hal"])
with open(W / "ratings.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["session", "talk", "team", "rater_id", "criterion", "score", "comment", "timestamp"])
    for t, (you, peers) in {"Team A": (5, 4.4), "Team B": (4.5, 4.0), "Team C": (3.5, 3.4)}.items():
        for c in ("data", "model", "results", "talk"):
            w.writerow(["demo", t, t, "teacher", c, you, "Clear problem, honest limits, a working demo app and a good answer to the question on leakage." if c == "talk" else "", ""])
            for k in range(6): w.writerow(["demo", t, t, f"s{k}", c, round(min(5, max(1, peers + random.choice([-1, 0, 0, 1])))), "", ""])
r = subprocess.run([sys.executable, str(DL / "project_check.py"), str(R), str(DL / "ml-team-project.json"), "--ratings", str(W / "ratings.csv"), "--repos-like", "group"],
                   env=env, capture_output=True, text=True, encoding="utf-8")
print(r.stdout or r.stderr)
spec = json.loads((DL / "ml-team-project.json").read_text(encoding="utf-8"))
items = spec["items"]; tp = spec["talk_points"]
head = "<th>Team</th>" + "".join(f"<th>{it['label']}<br><small>{it['points']}</small></th>" for it in items) + f"<th>Talk<br><small>you / students</small></th><th>Score<br><small>/100</small></th><th class=n>Notes</th>"
body = ""
for row in csv.DictReader(open(R / "project_check.csv", encoding="utf-8-sig")):
    pts = sum(it["points"] * {"o": 1, "~": spec["partial"]}.get(row[it["key"]], 0) for it in items)
    tt, pp = (float(row["talk_teacher"]) if row["talk_teacher"] else None), (float(row["talk_peers"]) if row["talk_peers"] else None)
    avg = (tt * spec["teacher_weight"] + pp * (1 - spec["teacher_weight"])) if tt and pp else (tt or pp or 0)
    sc = min(100, pts + round(min(1, avg / spec["talk_full_at"]) * tp, 1) + (spec["extra_points"] if row["extra"] == "True" else 0))
    band = "g9" if sc >= 90 else "g8" if sc >= 80 else "g7" if sc >= 70 else "g6" if sc >= 60 else "g0"
    cells = "".join(f"<td class=m{ {'o': 'o', '~': 'p'}.get(row[it['key']], 'z') }>{html.escape(row[it['key']])}</td>" for it in items)
    talk = f"{tt:g} / {pp:.1f}" if tt else "–"
    body += f"<tr><td>{row['team']}</td>{cells}<td>{talk}</td><td class={band}><b>{sc:g}</b></td><td class=n>{html.escape(row['notes'][:120])}</td></tr>"
shoot("project-check", f"<div class=w0><div class=b><i></i>Team project check · Project tab<span>Real output · made-up repos</span></div>"
      f"<table><tr>{head}</tr>{body}</table><p class=k>Each repo is searched for the README, proposal, the four notebooks, report and slides, by name and "
      "then by what the files say. o = found with real content, ~ = found but thin (¾ of the points), \\ = not found. The talk is your rating "
      "(60%) plus the students' average. Change any mark in the Project tab and the scores follow.</p></div>",
      "td.mo{color:#166534;font-weight:600;background:#f0fdf4}td.mp{color:#b45309;font-weight:700;background:#fffbeb}td.mz{color:#b91c1c;font-weight:700;background:#fdf2f8}"
      "td.n,th.n{text-align:left;font-size:12.5px;color:#3f3f46;width:300px}td.g9{background:#4ade80}td.g8{background:#fde047}td.g7{background:#fdba74}"
      "td.g6{background:#f87171}td.g0{background:#111;color:#fff}")
print("ok")
