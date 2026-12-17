"""Screenshot for the attendance check page, drawn from the report of a real run on the made-up class.

    python make_demo_data.py WORK/demo
    python attendance_compare.py WORK/demo/attendance
    python scripts/shot_attendance.py WORK

Needs openpyxl, Pillow and Google Chrome.
"""
import html, subprocess, sys
from pathlib import Path
import openpyxl
from PIL import Image

W = Path(sys.argv[1]).resolve()
book = openpyxl.load_workbook(W / "demo/attendance/_attendance_check/attendance_check.xlsx")
g = book["Demo-Circuits grid"]
rows = []
for r in g.iter_rows(min_row=1, max_row=g.max_row):
    cells = []
    for c in r[1:12]:
        v = "" if c.value is None else html.escape(str(c.value))
        bg = c.fill.fgColor.rgb if c.fill and c.fill.fill_type == "solid" else None
        style = f" style='background:#{bg[-6:]}'" if bg and bg[-6:] != "000000" else ""
        cells.append(f"<td{style}>{v}</td>")
    rows.append("<tr>" + "".join(cells) + "</tr>")
rows[0] = rows[0].replace("<td", "<th").replace("</td>", "</th>")
CSS = """*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,'Malgun Gothic',sans-serif;padding:44px 52px;overflow:hidden}
.w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}
.b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}
.b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}
table{border-collapse:collapse;font:17px 'JetBrains Mono',Consolas,monospace;margin:18px 24px}th{background:#fffbeb;color:#92400e;font:600 15px Inter}
th,td{padding:9px 12px;border:1px solid #e4e4e7;text-align:center;white-space:nowrap}td:first-child,td:nth-child(2){text-align:left;font-family:Inter}
.k{display:flex;gap:16px;margin:4px 24px;font:14px Inter;color:#3f3f46}.k b{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:5px}"""
key = "".join(f"<span><b style='background:#{c}'></b>{t}</span>" for c, t in [
    ("F8B4B4", "different"), ("FED7AA", "your file blank"), ("BFDBFE", "system blank"), ("DDD6FE", "excuse on one side"), ("E5E7EB", "only in one roster")])
page = (f"<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&family=JetBrains+Mono&display=swap' rel=stylesheet>"
        f"<style>{CSS}</style><div class=w><div class=b><i></i>attendance_check.xlsx: grid<span>Real output · made-up class</span></div>"
        f"<table>{''.join(rows)}</table><div class=k>{key}</div></div>")
f = W / "attendance_shot.html"; f.write_text(page, encoding="utf-8")
png = W / "attendance_shot.png"
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(Path("assets/img/shots/attendance-compare.webp"), quality=84, method=6)
print("ok attendance-compare.webp")
