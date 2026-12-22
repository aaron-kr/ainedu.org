"""Picture for the final sheet page, from a real run on the made-up class.

    python scripts/shot_final.py WORK

Makes the made-up class (downloads/make_demo_data.py) in WORK, adds made-up homework marks and
test scores, runs downloads/final_sheet.py and draws assets/img/shots/final-sheet.webp from the
FINAL workbook it wrote. The points, total and grade are worked out here with the sheet's own
default settings (the workbook itself holds formulas). Needs openpyxl, Pillow and Google Chrome.
"""
import csv, html, json, os, random, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
import openpyxl

SITE = Path(__file__).resolve().parent.parent
DL = SITE / "downloads"
W = Path(sys.argv[1]).resolve()
if W.exists(): shutil.rmtree(W, ignore_errors=True)
env = dict(os.environ, PYTHONIOENCODING="utf-8", AINEDU_STATS="off")
subprocess.run([sys.executable, str(DL / "make_demo_data.py"), str(W)], check=True, env=env, capture_output=True)
A = W / "attendance"
sys.path.insert(0, str(DL))
import attendance_compare as ac
conf = json.loads((A / "attendance_classes.json").read_text(encoding="utf-8"))
cls = conf["classes"][0]
rows = ac.sheet_with_students(ac.read_any(A / cls["mine"]))
idc = ac.id_column(rows); nc = ac.name_column(rows, ac.header_row(rows), idc)
roster = [(ac.s(rows[i][idc]), ac.s(rows[i][nc])) for i in ac.student_rows(rows, idc)]

random.seed(11)
hw = ["Ch 1 review", "Ch 2 review", "Ch 3 review", "Ch 4 review", "Ch 5 review", "Ch 6 review"]
with open(A / "homework_marks.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "name", *hw])
    for k, (sid, nm) in enumerate(roster):
        w.writerow([sid, nm, *[("\\" if k == 6 and j > 2 else random.choice("oooo~")) for j in range(len(hw))]])
for test, a in (("midterm", 60), ("final", 55)):
    with open(A / f"{test}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "version", "raw /40", "curved"])
        for k, (sid, nm) in enumerate(roster):
            raw = random.randint(14, 39); w.writerow([sid, "AB"[k % 2], raw, min(100, round(a + raw * 100 / 40 / 2, 1))])
cls.update(folder=".", final={
    "homework": [{"file": "homework_marks.csv", "role": "main"}],
    "tests": [{"name": "Midterm", "kind": "MID", "file": "midterm.csv", "id": "id", "parts": {"Ver": "version", "Raw": "raw", "Curved": "curved"}, "score": "Curved"},
              {"name": "Final", "kind": "FIN", "file": "final.csv", "id": "id", "parts": {"Ver": "version", "Raw": "raw", "Curved": "curved"}, "score": "Curved"}],
    "weights": {"att": 20, "hw": 20, "mid": 30, "fin": 30}})
(A / "attendance_classes.json").write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")
subprocess.run([sys.executable, str(DL / "final_sheet.py"), str(A)], check=True, env=env, capture_output=True)

ws = openpyxl.load_workbook(A / f"FINAL_attendance_{cls['name']}.xlsx").worksheets[0]
kinds = [ws.cell(5, j).value for j in range(1, ws.max_column + 1)]
att = [j + 1 for j, k in enumerate(kinds) if k == "A"]; hwc = [j + 1 for j, k in enumerate(kinds) if k == "H"]
mid = kinds.index("MID") + 1; fin = kinds.index("FIN") + 1
show = att[-6:]                                        # the last two class days
MARK = {"1D4ED8": "cb", "DC2626": "cr", "9CA3AF": "cg"}        # change markers are font colours now
BG = {"/": "ma", "x": "ml", "e": "me", "◆": "md"}
band = lambda v: "g9" if v >= 90 else "g8" if v >= 80 else "g7" if v >= 70 else "g6" if v >= 60 else "g0"
LET = {"A": "g9", "B": "g8", "C": "g7", "D": "g6", "F": "g0"}
head = "<th>Name</th>" + "".join(f"<th class=m>{ws.cell(3, j).value or ''}<br>{ws.cell(4, j).value}</th>" for j in show) \
       + "".join(f"<th class=m>{ws.cell(4, j).value}</th>" for j in hwc) + "<th>Mid</th><th>Final</th><th>Att</th><th>HW</th><th>Total</th><th>Grade</th>"
body = ""
cuts = [("A+", 95), ("A0", 90), ("B+", 85), ("B0", 80), ("C+", 75), ("C0", 70), ("D+", 65), ("D0", 60), ("F", 0)]
for r in range(7, ws.max_row + 1):
    if not ws.cell(r, 2).value: continue
    marks = [ws.cell(r, j).value or "" for j in att]
    a = len(att) - marks.count("/") - 0.5 * marks.count("x") - 0.75 * marks.count("◆")
    h = sum(2 if ws.cell(r, j).value == "o" else 1 if ws.cell(r, j).value == "~" else 0 for j in hwc)
    m, f_ = ws.cell(r, mid).value or 0, ws.cell(r, fin).value or 0
    tot = a / len(att) * 20 + min(1, h / (2 * len(hwc))) * 20 + m / 100 * 30 + f_ / 100 * 30
    gr = "F" if marks.count("/") >= len(att) / 4 else next(g for g, c in cuts if tot >= c)
    tds = ""
    for n, j in enumerate(show):
        c = ws.cell(r, j); col = MARK.get((c.font.color.rgb if c.font and c.font.color else "") [-6:] if c.font and c.font.color and isinstance(c.font.color.rgb, str) else "", "")
        tds += f"<td class='m {col} {BG.get(c.value, '')} {'wk' if n % 3 == 0 else ''}'>{html.escape(c.value or '')}</td>"
    tds += "".join(f"<td class='m h{ {'o': 'o', '~': 'p'}.get(ws.cell(r, j).value, 'n') }'>{html.escape(ws.cell(r, j).value or '')}</td>" for j in hwc)
    body += (f"<tr class={'z' if r % 2 == 0 else ''}><td>{html.escape(ws.cell(r, 3).value or '')}</td>{tds}<td class=wk>{m:g}</td><td>{f_:g}</td><td>{a:g}</td><td>{h}</td>"
             f"<td class={band(tot)}>{tot:.1f}</td><td class={LET[gr[0]]}>{gr}</td></tr>")
css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:40px 44px;overflow:hidden}"
       ".w0{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:670px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
       ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
       ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
       "table{border-collapse:collapse;font:15.5px Inter;width:100%}th{background:#fffbeb;color:#92400e;font-size:12.5px;font-weight:600}"
       "th,td{padding:9px 8px;border-bottom:1px solid #e4e4e7;text-align:center}td:first-child,th:first-child{text-align:left}"
       ".m{width:34px}tr.z td{background:#f1f5f9}td.ma{background:#f87171!important}td.ml{background:#fde047!important}td.me{background:#93c5fd!important}td.md{background:#c4b5fd!important}"
       "td.cb{color:#1d4ed8;font-weight:700;text-decoration:underline;box-shadow:inset 0 -3px #1d4ed8}td.cr{color:#dc2626;font-weight:700;box-shadow:inset 0 -3px #dc2626}td.cg{color:#9ca3af;font-style:italic}"
       "td.wk{border-left:2px solid #374151}td.ho{color:#166534;font-weight:600}td.hp{color:#b45309;font-weight:700}td.hn{color:#a1a1aa}"
       "td.g9,td.g8,td.g7,td.g6,td.g0{font-weight:700}td.g9{background:#4ade80!important}td.g8{background:#fde047!important}td.g7{background:#fdba74!important}td.g6{background:#f87171!important}td.g0{background:#111!important;color:#fff}"
       ".k{padding:12px 22px;color:#52525b;font-size:14px;line-height:1.5}.k s{display:inline-block;width:14px;height:14px;vertical-align:-2px;border-radius:3px;text-decoration:none}")
f = W / "final.html"
f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
             f"<style>{css}</style><div class=w0><div class=b><i></i>Final sheet · FINAL_attendance_Demo-Circuits.xlsx<span>Real output · made-up students</span></div>"
             f"<table><tr>{head}</tr>{body}</table><p class=k><s style='background:#f87171'></s> absent <s style='background:#fde047'></s> late <s style='background:#93c5fd'></s> excused &nbsp; "
             "<b style='color:#1d4ed8;text-decoration:underline'>blue mark</b>: change the system &nbsp; <b style='color:#dc2626'>red mark</b>: update your sheet &nbsp; "
             "total and grade: <s style='background:#4ade80'></s> 90+ <s style='background:#fde047'></s> 80s <s style='background:#fdba74'></s> 70s <s style='background:#f87171'></s> 60s <s style='background:#111'></s> under 60<br>"
             "Shown: the last two class days, every homework, the scores used, and the points, total and grade with the default settings.</p></div>", encoding="utf-8")
png = W / "final.png"
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/final-sheet.webp", quality=84, method=6)
print("ok")
