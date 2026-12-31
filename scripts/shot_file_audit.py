"""Picture for the file audit page, from a real run on a made-up teaching folder.

    python scripts/shot_file_audit.py WORK

Draws assets/img/shots/file-audit.webp. Needs Pillow and Google Chrome.
"""
import html, os, random, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

SITE = Path(__file__).resolve().parent.parent
W = Path(sys.argv[1]).resolve()
ROOT = W / "Teaching"
rng = random.Random(7)


def put(data: bytes, *paths):
    for p in paths:
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / p).write_bytes(data)


shutil.rmtree(ROOT, ignore_errors=True)
for i in range(1, 13):
    deck = rng.randbytes(1_800_000 + i * 90_000)
    put(deck, f"Slides/week{i:02}.pptx", *([f"Slides/week{i:02} (1).pptx"] if i % 3 == 0 else []),
        *([f"Old laptop/Slides/week{i:02}.pptx"] if i < 9 else []))
    put(rng.randbytes(240_000), f"Handouts/handout{i:02}.pdf", f"Old laptop/Handouts/handout{i:02}.pdf")
for i in range(60):
    put(rng.randbytes(45_000), f"Web class/project/node_modules/pkg{i}/index.js")
put(rng.randbytes(24_000_000), "Recordings/lecture01.mp4")

env = dict(os.environ, AINEDU_PRIVATE=str(W / "private"), AINEDU_STATS="off")
text = subprocess.run([sys.executable, str(SITE / "downloads/file_audit.py"), "scan", str(ROOT)],
                      capture_output=True, text=True, encoding="utf-8", env=env, check=True).stdout
text = re.sub(r"(keep them private\):\n  ).*", r"\1ainedu-private/out/file-audit/Teaching", text)
print(text)
css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:44px 52px;overflow:hidden}"
       ".w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
       ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
       ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
       "pre{font:17px/1.5 'JetBrains Mono','Cascadia Mono',Consolas,monospace;color:#27272a;padding:22px 28px;white-space:pre}")
f, png = W / "file-audit.html", W / "file-audit.png"
f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&family=JetBrains+Mono&display=swap' rel=stylesheet>"
             f"<style>{css}</style><div class=w><div class=b><i></i>File audit<span>Real output · made-up folder</span></div><pre>{html.escape(text.strip())}</pre></div>", encoding="utf-8")
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
               capture_output=True, timeout=90)
Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/file-audit.webp", quality=84, method=6)
