"""Picture for the excuse finder page, from a real run on made-up KakaoTalk exports.

    python scripts/shot_excuses.py WORK

Writes three made-up chats in the KakaoTalk PC export format to WORK/kakao,
runs downloads/excuse_finder.py on them and draws assets/img/shots/excuse-finder.webp
from the workbook it wrote. Needs openpyxl, Pillow and Google Chrome.
"""
import html, os, subprocess, sys
from pathlib import Path
from openpyxl import load_workbook
from PIL import Image

SITE = Path(__file__).resolve().parent.parent
W = Path(sys.argv[1]).resolve()
K = W / "kakao"
K.mkdir(parents=True, exist_ok=True)
HEAD = "{n} with Teacher KakaoTalk Chats\nDate Saved : 2099-12-22 11:13:06\n\n"
DAY = "--------------- 2099년 {m}월 {d}일 {w}요일 ---------------\n"
CHATS = {
    "demo-aspen": DAY.format(m=10, d=13, w="화") +
    "[demo-aspen] [오전 8:02] 교수님 안녕하세요, 오늘 아침에 열이 많이 나서 수업에 못 갈 것 같습니다. 죄송합니다.\n"
    "[Teacher] [오전 8:30] 네, 병원에 가면 진료확인서를 보내 주세요.\n"
    "[demo-aspen] [오후 2:10] 사진\n[demo-aspen] [오후 2:10] 진료확인서입니다. 감사합니다.\n",
    "demo-birch": DAY.format(m=11, d=2, w="월") +
    "[demo-birch] [오후 9:15] Hello professor, I will miss class on November 4 and 5 because of my visa\n"
    "appointment at the immigration office.\n"
    "[Teacher] [오후 9:40] OK, please send me the appointment confirmation.\n"
    "[demo-birch] [오후 9:41] 2 photos\n",
    "demo-cedar": DAY.format(m=11, d=24, w="화") +
    "[demo-cedar] [오후 2:04] 교수님, 내일 예비군 훈련 때문에 결석합니다. 공결 처리 가능할까요?\n"
    "[Teacher] [오후 3:09] 네, 통지서를 보내 주세요.\n" +
    DAY.format(m=12, d=1, w="화") +
    "[demo-cedar] [오후 1:30] Professor, the app shows me absent on 11/17 but I was in class.\n",
}
for i, (name, body) in enumerate(CHATS.items()):
    (K / f"KakaoTalk_20991222_111{i}_00_000_{name}.txt").write_text(HEAD.format(n=name) + body, encoding="utf-8")

env = dict(os.environ, AINEDU_PRIVATE=str(W / "private"), PYTHONIOENCODING="utf-8")
subprocess.run([sys.executable, str(SITE / "downloads/excuse_finder.py"), "--kakao", str(K), "--me", "Teacher",
                "--since", "2099-09-01", "--until", "2099-12-31"], check=True, env=env)
ws = load_workbook(W / "private/out/excuses/excuses.xlsx")["requests"]
rows = list(ws.iter_rows(min_row=2, values_only=True))
cells = "".join(
    f"<tr><td>{html.escape(r[2])}</td><td>{r[4]:%m-%d}</td><td>{html.escape(r[5] or '')}<br><small>{html.escape(r[6] or '')}</small></td>"
    f"<td class=r>{html.escape(r[7])}</td><td>{'yes' if r[8] else ''}</td><td class=msg>{html.escape(r[10][:90])}…</td><td class=dec>▾</td></tr>"
    for r in rows)
css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,'Malgun Gothic',sans-serif;padding:44px 52px;overflow:hidden}"
       ".w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
       ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
       ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
       "table{border-collapse:collapse;font:16px Inter,'Malgun Gothic';width:100%}th{background:#fffbeb;text-align:left;color:#92400e;white-space:normal}"
       "th,td{padding:12px 14px;white-space:nowrap;border-bottom:1px solid #e4e4e7;vertical-align:top}small{color:#71717a}.msg{font-size:14px;color:#3f3f46;width:330px;white-space:normal}"
       ".r{white-space:normal;width:210px}.dec{background:#fff7ed;color:#9a3412;text-align:center}")
f = W / "excuse-finder.html"
f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&display=swap' rel=stylesheet>"
             f"<style>{css}</style><div class=w><div class=b><i></i>Excuse finder · requests sheet<span>Real output · made-up chats</span></div>"
             "<table><tr><th>Chat</th><th>Sent</th><th>Class day(s)</th><th>Reason</th><th>Evidence</th><th>Their message</th><th>Decision</th></tr>"
             f"{cells}</table></div>", encoding="utf-8")
png = W / "excuse-finder.png"
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/excuse-finder.webp", quality=84, method=6)
