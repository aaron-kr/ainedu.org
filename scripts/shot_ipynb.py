"""Picture for the notebook homework check page, from a real run on made-up notebooks.

    python scripts/shot_ipynb.py WORK

Writes a made-up roster, two original notebooks and eight students' copies (collector
layout: <assignment>/files/<학번>_<name>_<file>.ipynb) to WORK, runs
downloads/ipynb_homework_check.py and draws assets/img/shots/ipynb-homework-check.webp
from the ipynb_marks.csv it wrote. Needs Pillow and Google Chrome.
"""
import csv, html, json, subprocess, sys
from pathlib import Path
from PIL import Image

SITE = Path(__file__).resolve().parent.parent
W = Path(sys.argv[1]).resolve()
C = W / "Demo class"
names = ["Aspen", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel"]
ids = [f"2099{n:05d}" for n in range(10101, 10109)]
C.mkdir(parents=True, exist_ok=True)
with open(C / "attendance_Demo.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "name"]); w.writerows(zip(ids, names))

def md(t): return {"cell_type": "markdown", "metadata": {}, "source": t}
def code(t, run=None, err=False, ts=None):
    c = {"cell_type": "code", "metadata": {}, "execution_count": run, "source": t, "outputs": []}
    if run:
        c["outputs"] = [{"output_type": "error", "ename": "ImportError", "evalue": "old library", "traceback": []} if err
                        else {"output_type": "stream", "name": "stdout", "text": f"result {run}\n"}]
        c["metadata"]["executionInfo"] = {"timestamp": ts + run * 60000, "status": "ok"}
    return c

DAY = {"Entropy": 4102444800000, "Huffman": 4103654400000}      # two made-up 2100 dates, ms
def notebook(topic, run_upto, answer=None, ts=None, error_at=None):
    t = ts or DAY[topic]
    cells = [md(f"# {topic}\nRun every cell."), *[code(f"step_{i} = {i}\nprint(step_{i})",
             run=(i if i <= run_upto else None), err=(i == error_at), ts=t) for i in range(1, 9)],
             md("## Questions\n1. What does the result show?\n2. What would change with more data?")]
    if answer:
        cells.append(md(answer))
    return {"cells": cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 5}

plan = {  # student: (Entropy, Huffman) as (cells run, answer, special)
    0: ((8, "It grows with uncertainty.", None), (8, "Shorter codes for common symbols.", None)),
    1: ((8, "More data, better estimate.", None), (3, "Not sure.", None)),
    2: ((8, None, None), (8, "Codes get shorter.", None)),
    3: ((8, "Entropy is the average surprise.", "copy"), (8, "Prefix codes.", None)),
    4: ((8, "It is the limit.", "copy"), (5, "It stopped at an old import.", "error")),
    5: ((0, None, None), None),
    6: ((8, "Close to the bound.", None), (8, "Fewer bits.", None)),
    7: (None, None),
}
for topic in DAY:
    (C / "_classroom" / topic / "files").mkdir(parents=True, exist_ok=True)
    (C / "_classroom" / "Templates").mkdir(parents=True, exist_ok=True)
    (C / "_classroom" / "Templates" / f"[Template] {topic.lower()}.ipynb").write_text(json.dumps(notebook(topic, 0)), encoding="utf-8")
for s, work in plan.items():
    for topic, w_ in zip(DAY, work):
        if w_ is None:
            continue
        run, ans, special = w_
        nb = notebook(topic, run, ans, ts=DAY[topic] + (0 if special == "copy" else s * 3600000 + 7),
                      error_at=run if special == "error" else None)
        (C / "_classroom" / topic / "files" / f"{ids[s]}_{names[s]}_{topic.lower()}.ipynb").write_text(json.dumps(nb), encoding="utf-8")

subprocess.run([sys.executable, str(SITE / "downloads/ipynb_homework_check.py"), str(C), "--answers"],
               check=True, env={"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": "C:/Windows", "AINEDU_STATS": "off"})
rows = list(csv.reader(open(C / "ipynb_marks.csv", encoding="utf-8-sig")))
notes = {(r[0], r[3]): r[12] for r in csv.reader(open(C / "ipynb_notes.csv", encoding="utf-8-sig"))}
keep = [0, 1, 3, 4, 5]                                  # id, name, Entropy, Huffman, points
cls = {"o": "o", "~": "h", "\\": "n"}
head = "".join(f"<th>{html.escape(rows[0][i])}</th>" for i in keep) + "<th>why</th>"
body = ""
for r in rows[1:]:
    why = "; ".join(x for x in (notes.get((r[0], "Entropy"), ""), notes.get((r[0], "Huffman"), "")) if x)
    why = why.replace(" (they may be in the Classroom comments)", "").replace(": outputs probably not from the student's own run", "")
    body += "<tr>" + "".join(f"<td class={cls.get(r[i], '')}>{html.escape(r[i])}</td>" for i in keep) + f"<td class=w>{html.escape(why)}</td></tr>"
css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:44px 52px;overflow:hidden}"
       ".w0{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
       ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
       ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
       "table{border-collapse:collapse;font:17px Inter;width:100%}th{background:#fffbeb;text-align:left;color:#92400e;font-size:14px}"
       "th,td{padding:12px 14px;border-bottom:1px solid #e4e4e7}td.o{color:#166534;font-weight:600}td.h{color:#b45309;font-weight:700;background:#fffbeb}"
       "td.n{color:#a1a1aa}td.w{font-size:13.5px;color:#52525b}.k{padding:14px 22px;color:#52525b;font-size:14.5px}")
f = W / "ipynb.html"
f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
             f"<style>{css}</style><div class=w0><div class=b><i></i>Notebook homework check · ipynb_marks.csv<span>Real output · made-up students</span></div>"
             f"<table><tr>{head}</tr>{body}</table><p class=k>o run and answered · ~ ran under half, no answers, same Colab run as another notebook, or late · \\ nothing. "
             "Elm's second notebook stopped at an old import: counted as run up to there.</p></div>", encoding="utf-8")
png = W / "ipynb.png"
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/ipynb-homework-check.webp", quality=84, method=6)
print("ok")
