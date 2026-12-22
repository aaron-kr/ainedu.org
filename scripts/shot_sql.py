"""Picture for the SQL exam grader page, from a real run on made-up repos.

    python scripts/shot_sql.py WORK [--port 3399]

Writes five made-up student repos with the usual mistakes into WORK, grades them with downloads/sql_grade.py
and the demo exam (downloads/demo-shop.json + demo-shop.sql) on a local throwaway MySQL / MariaDB server
(it must already be running on the port), and draws assets/img/shots/sql-exam-grader.webp from the CSV.
Needs pymysql, Pillow and Google Chrome.
"""
import csv, html, os, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

SITE = Path(__file__).resolve().parent.parent
DL = SITE / "downloads"
W = Path(sys.argv[1]).resolve()
port = sys.argv[sys.argv.index("--port") + 1] if "--port" in sys.argv else "3399"
if W.exists(): shutil.rmtree(W, ignore_errors=True)
R = W / "repos"; R.mkdir(parents=True)
ref = (DL / "demo-shop.sql").read_text(encoding="utf-8")
PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")

def repo(name, sql, folder="midterm", shots=2):
    d = R / f"db-files-{name}" / folder if folder else R / f"db-files-{name}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "exam.sql").write_text(sql, encoding="utf-8")
    for k in range(shots): (d / f"result{k + 1}.png").write_bytes(PNG)

repo("demo-aspen", ref)                                                                    # all right
repo("demo-birch", ref.replace(" NOT NULL UNIQUE", " NOT NULL").replace(" ORDER BY price DESC", ""))   # no UNIQUE, no ORDER BY
repo("demo-cedar", re.sub(r"\bproduct\b", "products", ref), folder="", shots=1)            # other table name, not in midterm/
repo("demo-elm", ref.replace("USE shop_db;", "").replace(") VALUES", ") VALUES ('ruler', 900),", 1)
     .replace("WHERE product_id = 1", ""))                                                  # no USE, an extra row, UPDATE without WHERE
repo("demo-fir", ref.replace("SELECT * FROM product;", "SELECT * FROM product;\nDROP TABLE product;"), shots=0)   # a DROP left in the file

env = dict(os.environ, PYTHONIOENCODING="utf-8", AINEDU_STATS="off")
r = subprocess.run([sys.executable, str(DL / "sql_grade.py"), "exam", str(R), str(DL / "demo-shop.json"), "--prefix", "db-files-", "--port", port],
                   env=env, capture_output=True, text=True, encoding="utf-8")
print(r.stdout or r.stderr)
rows = list(csv.DictReader(open(R / "sql_exam_demo-shop.csv", encoding="utf-8-sig")))
parts = ["1", "2", "3", "4", "5", "shots"]
caps = {"1": 8, "2": 6, "3": 5, "4": 4, "5": 6, "shots": 1}
head = "<th>Account</th>" + "".join(f"<th>{'Q' + p if p != 'shots' else 'Shots'}<br><small>/{caps[p]}</small></th>" for p in parts) + "<th>Score<br><small>/30</small></th><th class=n>Notes</th>"
body = ""
for row in rows:
    tds = ""
    for p in parts:
        v = float(row[p] or 0); cls = "f" if v >= caps[p] - 1e-9 else ("z" if v == 0 else "p")
        tds += f"<td class={cls}>{v:g}</td>"
    sc = float(row["score"]); band = "g9" if sc >= 27 else "g8" if sc >= 24 else "g7" if sc >= 21 else "g6" if sc >= 18 else "g0"
    body += f"<tr><td>{html.escape(row['account'])}</td>{tds}<td class={band}><b>{sc:g}</b></td><td class=n>{html.escape(row['notes'])}</td></tr>"
css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:40px 44px;overflow:hidden}"
       ".w0{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:670px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
       ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
       ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
       "table{border-collapse:collapse;font:15px Inter;width:100%}th{background:#fffbeb;color:#92400e;font-size:12.5px;font-weight:600}small{font-weight:400;color:#b45309}"
       "th,td{padding:11px 8px;border-bottom:1px solid #e4e4e7;text-align:center}td:first-child,th:first-child{text-align:left;padding-left:18px}"
       "td.n,th.n{text-align:left;font-size:13px;color:#3f3f46;width:430px}td.f{color:#166534;font-weight:600}td.p{color:#b45309;font-weight:700;background:#fffbeb}td.z{color:#b91c1c;font-weight:700;background:#fef2f2}"
       "td.g9{background:#4ade80}td.g8{background:#fde047}td.g7{background:#fdba74}td.g6{background:#f87171}td.g0{background:#111;color:#fff}"
       ".k{padding:14px 22px;color:#52525b;font-size:14px;line-height:1.55}")
f = W / "sql.html"
f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
             f"<style>{css}</style><div class=w0><div class=b><i></i>SQL exam grader · sql_exam_demo-shop.csv<span>Real output · made-up repos</span></div>"
             f"<table><tr>{head}</tr>{body}</table><p class=k>Each file was run on a throwaway local MariaDB, statement by statement, and checked against the "
             "reference solution: the tables it built, the results it printed and the rows left at the end. Green = full marks, amber = part, red = none.</p></div>", encoding="utf-8")
png = W / "sql.png"
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/sql-exam-grader.webp", quality=84, method=6)
print("ok")
