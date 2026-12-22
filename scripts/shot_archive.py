"""Picture for the pre-archive clean-up page, from a real run on a made-up semester.

    python scripts/shot_archive.py WORK

Builds WORK/Spring-2099 (two made-up classes: student repos with node_modules,
caches and Visual Studio build folders; phone photos of homework; a ZIP that is
already unzipped), runs downloads/pre_archive_cleanup.py scan on it, and draws
assets/img/shots/pre-archive-cleanup.webp. Needs Pillow, Git and Google Chrome.
"""
import html, os, random, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

SITE = Path(__file__).resolve().parent.parent
W = Path(sys.argv[1]).resolve()
SEM = W / "Spring-2099"
STUDENTS = ["demo-aspen", "demo-birch", "demo-cedar", "demo-elm", "demo-fir", "demo-hazel"]
rng = random.Random(7)


def blob(p: Path, n: int):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(rng.randbytes(n))


def photo(p: Path, w=4032, h=3024):
    p.parent.mkdir(parents=True, exist_ok=True)
    im = Image.effect_noise((w, h), 40).convert("RGB")
    d = ImageDraw.Draw(im)
    for _ in range(120):
        d.line([(rng.randrange(w), rng.randrange(h)) for _ in range(2)], fill=(rng.randrange(256),) * 3, width=6)
    im.save(p, quality=95)


def build():
    shutil.rmtree(SEM, ignore_errors=True)
    for s in STUDENTS:  # web class: one repo per student
        r = SEM / "Demo-Web" / f"project-{s}"
        r.mkdir(parents=True)
        (r / "index.js").write_text("console.log('hi')\n")
        (r / "package.json").write_text("{}\n")
        subprocess.run(["git", "init", "-q", str(r)], check=True)
        subprocess.run(["git", "-C", str(r), "add", "."], check=True)
        subprocess.run(["git", "-C", str(r), "-c", f"user.name={s}", "-c", "user.email=demo@example.com",
                        "commit", "-qm", "first version"], check=True)
        for i in range(40):
            blob(r / "node_modules" / f"pkg{i}" / "index.js", 60_000)
        blob(r / "__pycache__" / "tool.cpython-312.pyc", 30_000)
        (r / ".DS_Store").write_bytes(b"\0" * 6148)
    for s in STUDENTS[:4]:  # C class: Visual Studio projects
        p = SEM / "Demo-C" / s / "hw3"
        (p).mkdir(parents=True)
        (p / "main.c").write_text("int main(void){return 0;}\n")
        blob(p / "x64" / "Debug" / "hw3.pdb", 1_500_000)
        blob(p / "x64" / "Debug" / "hw3.ilk", 700_000)
        blob(p / ".vs" / "hw3" / "v17" / "Browse.VC.db", 3_000_000)
    for s in STUDENTS:  # homework photos from Google Drive, plus the Drive ZIP
        photo(SEM / "Demo-Math" / "week05" / f"{s}_week05.jpg")
    shutil.make_archive(str(SEM / "Demo-Math" / "week05"), "zip", SEM / "Demo-Math", "week05")


def shot(text: str):
    css = ("*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,sans-serif;padding:44px 52px;overflow:hidden}"
           ".w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}"
           ".b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}"
           ".b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}"
           "pre{font:17px/1.5 'JetBrains Mono','Cascadia Mono',Consolas,monospace;color:#27272a;padding:22px 28px;white-space:pre}")
    f = W / "pre-archive-cleanup.html"
    f.write_text("<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&family=JetBrains+Mono&display=swap' rel=stylesheet>"
                 f"<style>{css}</style><div class=w><div class=b><i></i>Pre-archive clean-up<span>Real output · made-up semester</span></div><pre>{html.escape(text)}</pre></div>", encoding="utf-8")
    png = W / "pre-archive-cleanup.png"
    subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={W / 'chr'}", "--window-size=1200,750", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()],
                   capture_output=True, timeout=90)
    Image.open(png).convert("RGB").crop((0, 0, 1200, 750)).save(SITE / "assets/img/shots/pre-archive-cleanup.webp", quality=84, method=6)


build()
env = dict(os.environ, AINEDU_PRIVATE=str(W / "private"), PYTHONIOENCODING="utf-8")
out = subprocess.run([sys.executable, str(SITE / "downloads/pre_archive_cleanup.py"), "scan", str(SEM)],
                     capture_output=True, text=True, encoding="utf-8", env=env, check=True).stdout
out = re.sub(r"Plan \(has paths, keep private\): .*?(\s+\[)", r"Plan (has paths, keep private): ainedu-private/out/archive/Spring-2099-plan.txt\1", out)
print(out)
shot(out.strip("\n"))
