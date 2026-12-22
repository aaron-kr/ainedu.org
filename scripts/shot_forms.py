"""Picture for the Forms homework check page, from a real run on made-up quiz responses.

    python scripts/shot_forms.py WORK

Writes a made-up roster and three made-up Google Forms response sheets to WORK,
runs downloads/forms_homework_check.py and draws assets/img/shots/forms-homework-check.webp
from the homework_marks.csv it wrote. Needs openpyxl, Pillow and Google Chrome.
"""
import csv, datetime as dt, html, subprocess, sys
from pathlib import Path
from openpyxl import Workbook
from PIL import Image

SITE = Path(__file__).resolve().parent.parent
W = Path(sys.argv[1]).resolve()
Q = W / "Homework Quiz Results"
Q.mkdir(parents=True, exist_ok=True)
names = ["Aspen", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel"]
ids = [f"2099{n:05d}" for n in range(10101, 10109)]
with open(W / "attendance_Demo.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "name"]); w.writerows(zip(ids, names))
D = dt.datetime
quizzes = {  # quiz: list of (student index or typed text, day, score)
    "Ch 1. Basic Concepts": [(0, D(2099, 9, 14), 9), (1, D(2099, 9, 15), 8), (2, D(2099, 9, 15), 4), (3, D(2099, 9, 16), 10),
                             (4, D(2099, 9, 16), 7), ("209910160 Fern", D(2099, 9, 16), 9), (6, D(2099, 9, 13), 10)],
    "Ch 2. Basic Laws": [(0, D(2099, 9, 28), 10), (1, D(2099, 9, 29), 6), (2, D(2099, 9, 29), 3), (2, D(2099, 10, 1), 8),
                         (3, D(2099, 9, 30), 9), (5, D(2099, 9, 30), 7), (6, D(2099, 11, 20), 9)],
    "Ch 3. Methods of Analysis": [(0, D(2099, 10, 12), 8), (1, D(2099, 10, 12), 9), (3, D(2099, 10, 13), 5),
                                  (4, D(2099, 10, 13), 10), (5, D(2099, 10, 14), 9), (6, D(2099, 10, 12), 7)],
}
for q, subs in quizzes.items():
    wb = Workbook(); ws = wb.active; ws.title = "Form Responses 1"
    ws.append(["Timestamp", "Score", "Student number", "Name"] + [f"Q{i}" for i in range(1, 11)])
    for who, t, sc in subs:
        sid, nm = (ids[who], names[who]) if isinstance(who, int) else who.split(" ", 1)
        ws.append([t, float(sc), float(sid), nm] + ["x"] * 10)
    wb.save(Q / f"{q} (Responses).xlsx")

subprocess.run([sys.executable, str(SITE / "downloads/forms_homework_check.py"), str(Q), "--since", "2099-09-01"],
               check=True, env={"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": "C:/Windows"})
rows = list(csv.reader(open(Q / "homework_marks.csv", encoding="utf-8-sig")))
cls = {"o": "o", "~": "h", "\\": "n"}
head = "".join(f"<th>{html.escape(h)}</th>" for h in rows[0])
body = "".join("<tr>" + "".join(
    f"<td class={cls.get(c, '')}>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:44px 52px;overflow:hidden}"
       ".w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
       ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
       ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
       "table{border-collapse:collapse;font:18px Inter;width:100%}th{background:#fffbeb;text-align:left;color:#92400e;font-size:15px}"
       "th,td{padding:13px 16px;border-bottom:1px solid #e4e4e7}td.o{color:#166534;font-weight:600}td.h{color:#b45309;font-weight:700;background:#fffbeb}"
       "td.n{color:#a1a1aa}.k{padding:16px 22px;color:#52525b;font-size:15px}")
f = W / "forms.html"
f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
             f"<style>{css}</style><div class=w><div class=b><i></i>Forms homework check · homework_marks.csv<span>Real output · made-up students</span></div>"
             f"<table><tr>{head}</tr>{body}</table><p class=k>o submitted · ~ last score half or less, or a month late · \\ nothing. "
             "Fern typed 209910160 (two digits swapped): matched by the name.</p></div>", encoding="utf-8")
png = W / "forms.png"
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/forms-homework-check.webp", quality=84, method=6)
