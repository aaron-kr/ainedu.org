"""Screenshots for score-tab, discussions-check and peer-activity (illustrations, made-up data).

    python scripts/shot_more.py WORK

The three tools read live GitHub data or a real final sheet, so these pictures are drawn from made-up
students with exactly the columns and colours the tools write. Needs Pillow and Google Chrome.
"""
import sys, html, subprocess
from pathlib import Path
from PIL import Image

S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True); SITE = Path(".")
CSS = """*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:'Inter','Malgun Gothic',sans-serif;padding:44px 52px;overflow:hidden}
.w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}
.b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}
.b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}
table{border-collapse:collapse;font:17px Inter;width:100%}th{background:#fffbeb;text-align:left;color:#92400e;font-size:14px;vertical-align:bottom}
th,td{padding:9px 12px;border-bottom:1px solid #e4e4e7}td{white-space:nowrap}td.sm{white-space:normal}td.c,th.c{text-align:center}
.x{background:#FFC7CE}.t{background:#FFEB9C}.g{background:#BBF7D0}.y{background:#FEF08A}.o{background:#FDBA74}.rd{background:#FCA5A5}
.note{padding:16px 22px;font-size:16px;color:#3f3f46;line-height:1.5}.sm{font-size:13px;color:#71717a}"""
ILL = "Illustration · made-up data"

def page(name, title, inner):
    f = S / f"{name}.html"
    f.write_text(f"<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
                 f"<style>{CSS}</style><div class=w><div class=b><i></i>{html.escape(title)}<span>{ILL}</span></div>{inner}</div>", encoding="utf-8")
    png = S / f"_{name}.png"
    subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={S / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=6000", f"--screenshot={png}", f.as_uri()],
                   capture_output=True, timeout=90)
    Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / f"assets/img/shots/{name}.webp", quality=84, method=6)
    print("wrote", name)

mk = {'\\': 'x', '~': 't'}
def cell(v, cls=''):
    return f"<td class='c {cls}'>{html.escape(str(v))}</td>"

# ── Score tab ───────────────────────────────────────────────
parts = [("Lit review", 100, 30), ("Paper", 100, 40), ("Talk", 100, 30)]
rows = [("S001", "demo-aspen", "", [92, 88, 95]), ("S002", "demo-birch", "", [85, 0, 90]),
        ("S003", "demo-cedar", "ASK: final paper", [78, 0, 0]), ("S004", "demo-elm", "", [95, 91, 88]),
        ("S005", "demo-fir", "", [70, 82, 75]), ("S006", "demo-hazel", "", [88, 79, 93]), ("S007", "demo-larch", "", [60, 65, 80])]
def score(v): return round(sum(x / m * w for x, (_, m, w) in zip(v, parts)) / sum(w for *_, w in parts) * 100, 1)
def band(s): return 'g' if s >= 90 else 'y' if s >= 80 else 'o'
t = ("<table><tr><th></th><th></th><th></th><th></th><th></th><th class=c>weight</th>" + "".join(f"<th class=c style='background:#fef9c3'>{w}</th>" for *_, w in parts) + "</tr>"
     "<tr><th>ID</th><th>Account</th><th>Check</th><th class=c>Parts given</th><th class=c>Parts missing</th><th class=c>Project score</th>" + "".join(f"<th class=c>{p}<br><span class=sm>/ {m}</span></th>" for p, m, _ in parts) + "</tr>")
for sid, acc, flag, v in rows:
    given = sum(1 for x in v if x); s = score(v)
    t += (f"<tr><td>{sid}</td><td>{acc}</td><td class='{'rd' if flag else ''}'>{flag}</td>" + cell(given) + cell(len(v) - given, 'rd' if given < len(v) else '')
          + f"<td class='c {band(s)}'><b>{s}</b></td>" + "".join(cell(x, 'rd' if not x else '') for x in v) + "</tr>")
t += "</table><div class=note>Change a weight (yellow) or a score and the Project score follows; the FINAL tab's Proj column looks it up by student number. Red = missing (counts as 0) or something to check.</div>"
page("score-tab", "Score tab in the final sheet", t)

# ── Discussions check ───────────────────────────────────────
weeks = ["W1 (optional)", "W2", "W3", "W4", "W5", "W6"]
disc = [("S001", "demo-aspen", "oooooo", 2, 9, 5, 2), ("S002", "demo-birch", " oo~oo", 0, 3, 2, 1), ("S003", "demo-cedar", " o\\\\~\\", 1, 0, 0, None),
        ("S004", "demo-elm", "oooooo", 0, 5, 4, 2), ("S005", "demo-fir", " ~oooo", 0, 1, 1, 1), ("S006", "demo-hazel", " \\\\\\\\\\", 0, 0, 0, None),
        ("S007", "demo-larch", "o~oooo", 3, 0, 0, None)]
t = "<table><tr><th>ID</th><th>GitHub</th>" + "".join(f"<th class=c>{w}</th>" for w in weeks) + "<th class=c>o</th><th class=c>~</th><th class=c>\\</th><th class=c>AI line</th><th class=c>Replies</th><th class=c>Reply weeks</th><th class=c>Bonus</th></tr>"
for sid, acc, m, ai, rep, rw, bonus in disc:
    marks = [x.strip() for x in m]
    t += f"<tr><td>{sid}</td><td>{acc}</td>" + "".join(cell(x, mk.get(x, '')) for x in marks)
    t += cell(marks.count('o')) + cell(marks.count('~')) + cell(marks.count('\\')) + cell(ai) + cell(rep) + cell(rw) + cell(bonus or '') + "</tr>"
t += "</table><div class=note>One reflection a week with every part of the template = o (week 1 optional, blank if skipped). Replies to classmates never lower a mark: they earn a bonus (here 1 point for replies in 1+ weeks, 2 points for 4+), written to a CSV the final sheet adds as Extra.</div>"
page("discussions-check", "Discussions check", t)

# ── Peer activity ───────────────────────────────────────────
peer = [("S001", "demo-aspen", "team-ledger", "o", 4, 3, "o", 2, 6, 3, ""), ("S002", "demo-birch", "team-ledger", "~", 2, 2, "", 0, 4, 1, ""),
        ("S003", "demo-cedar", "team-orbit", "o", 3, 3, "~", 1, 2, 0, ""), ("S004", "demo-elm", "team-orbit", "\\", 0, 0, "", 0, 9, 7, ""),
        ("S005", "demo-fir", "team-quill", "o", 5, 4, "o", 3, 1, 2, ""), ("S006", "demo-hazel", "", "\\", 0, 0, "", 0, 0, 0, "no team repo with enough commits"),
        ("S007", "demo-larch", "team-quill", "~", 1, 1, "", 0, 3, 0, "")]
t = ("<table><tr><th>ID</th><th>GitHub</th><th>Team repo</th><th class=c>Issues (3)</th><th class=c>Issues on other teams</th><th class=c>Teams reviewed</th>"
     "<th class=c>PRs (2)</th><th class=c>PRs to other repos</th><th class=c>Own-repo issues</th><th class=c>Own-repo PRs</th><th>Notes</th></tr>")
for sid, acc, team, im, ni, nt, pm, npr, oi, op, note in peer:
    t += (f"<tr><td>{sid}</td><td>{acc}</td><td>{team}</td>" + cell(im, mk.get(im, '')) + cell(ni) + cell(nt) + cell(pm, mk.get(pm, '')) + cell(npr)
          + cell(oi) + cell(op) + f"<td class=sm>{note}</td></tr>")
t += "</table><div class=note>Issues and pull requests each student opened on <b>other</b> teams' repos (teacher accounts and bots left out). A second sheet lists every issue and PR with its date and length, so a one-line issue is easy to spot.</div>"
page("peer-activity", "Peer activity check", t)
