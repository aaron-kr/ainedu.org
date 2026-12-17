"""Draw the tool screenshots in assets/img/shots from real runs on the made-up class.

    python scripts/make_shots.py WORK

WORK must hold demo/ (from make_demo_data.py), o/<tool>.json (from run_tool.py),
o/stats/ (repo_stats.py output) and live/<app>.png (Chrome screenshots of the three web apps).
Needs Pillow and Google Chrome.
"""
import json,sys,html,subprocess,re,csv,base64
from pathlib import Path
from PIL import Image
S=Path(sys.argv[1]); SITE=Path("."); O=S/"o"; D=S/"demo/private/out"; H=S/"shot_html"; H.mkdir(exist_ok=True)
J=lambda n:json.load(open(O/f"{n}.json",encoding="utf-8"))
def clean(t): return re.sub(r"(?i)[a-z]:[\\/]\S*?[\\/]demo(?=[\\/])", "ainedu-demo", t)
def lines(t,a=0,b=None): return "\n".join(clean(t).strip("\n").split("\n")[a:b])
CSS="""*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:'Inter','Malgun Gothic',sans-serif;padding:44px 52px;overflow:hidden}
.w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}
.b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}
.b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}
pre{font:FSpx/1.5 'JetBrains Mono','Cascadia Mono',Consolas,monospace;color:#27272a;padding:24px 28px;white-space:pre}
table{border-collapse:collapse;font:22px Inter;width:100%}th{background:#fffbeb;text-align:left;color:#92400e}th,td{padding:13px 20px;border-bottom:1px solid #e4e4e7}
.c{padding:26px 30px;font-size:19px;line-height:1.5}.r{display:flex;gap:18px}.r img{border:1px solid #e4e4e7;border-radius:8px}.o{color:#15803d}.m{color:#b91c1c}.p{color:#b45309}"""
def mark(t):
    t=html.escape(t); return t
def page(name,title,tag,inner,fs=18):
    f=H/f"{name}.html"; f.write_text(f"<!doctype html><meta charset=utf-8><link href='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&family=JetBrains+Mono&display=swap' rel=stylesheet><style>{CSS.replace('FS',str(fs))}</style><div class=w><div class=b><i></i>{title}<span>{tag}</span></div>{inner}</div>",encoding="utf-8")
    shot(name,f.as_uri())
def shot(name,url):
    png=S/"live"/f"_{name}.png"
    subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe","--headless=new","--disable-gpu","--hide-scrollbars",f"--user-data-dir={S/'chr'}","--window-size=1200,750","--virtual-time-budget=8000",f"--screenshot={png}",url],capture_output=True,timeout=90)
    save(png,name)
def save(png,name): Image.open(png).convert("RGB").crop((0,0,1200,750)).save(SITE/f"assets/img/shots/{name}.webp",quality=84,method=6)
def T(name,title,text,fs=18): page(name,title,"Real output · made-up class",f"<pre>{mark(text)}</pre>",fs)
def tab(path,rows=9,drop=(),ren={}):
    R=list(csv.reader(open(path,encoding="utf-8-sig"))); k=[i for i,h in enumerate(R[0]) if h not in drop]
    return "<table><tr>"+"".join(f"<th>{html.escape(ren.get(R[0][i],R[0][i]))}</th>" for i in k)+"</tr>"+"".join("<tr>"+"".join(f"<td>{html.escape(r[i])}</td>" for i in k)+"</tr>" for r in R[1:rows+1])+"</table>"
REAL="Real output · made-up class"; ILL="Illustration · made-up data"
T("classroom-grader","Weekly repo checker",lines(J("classroom_grader")[-1]),25)
T("repo-file-scanner","Semester repo scanner",lines(J("repo_file_scanner")[-1],2),26)
T("repo-file-counter","Repo file counter","\n".join(l[:86] for l in lines(J("repo_file_counter")[-2]).split("\n")),20)
page("source-files-per-assignment","Source files per assignment",REAL,tab(D/"source_files_per_assignment/source_file_counts.csv",10,ren={"":"student"}))
T("readme-url-counter","README link counter","\n".join(l for l in lines(J("readme_url_counter")[1]).split("\n") if "Done" not in l),27)
T("directory-tree","Submission folder tree",lines(open(D/"directory_tree/directory_tree.txt",encoding="utf-8").read(),0,21),18)
T("python-run-checker","Python run checker","\n".join(re.sub(r" \(C:.*","",l)[:98] for l in lines(J("python_run_checker")[1],0,-2).split("\n")),17)
T("php-grader","Similarity grader for PHP",lines(J("php_grader")[-2]),21)
page("qr-attendance-processor","QR attendance table",REAL,tab(D/"attendance/attendance_DEMO.csv"))
im=lambda n:"data:image/png;base64,"+base64.b64encode((O/"stats"/n).read_bytes()).decode()
page("repo-stats","Team repo statistics",REAL,f"<div class=c><div class=r><img src='{im('fig1_churn.png')}' width=520><img src='{im('fig3_commits.png')}' width=520></div><div class=r style='margin-top:18px;align-items:center'><img src='{im('fig2_ai_tasks.png')}' width=430><pre style='font-size:15px;padding:0'>{html.escape(chr(10).join((O/'stats/table1.md').read_text(encoding='utf-8').split(chr(10))[4:]))}</pre></div></div>")
L=J("deidentification_lab_student")
page("deidentification-lab","De-identification lab (Korean)",REAL.replace("class","patients"),f"<pre>{mark(lines(L[4],0,9)+chr(10)*2+lines(L[5]))}</pre>",17)
page("google-classroom-collector","Google Classroom collector",ILL,"<table><tr><th>student</th><th>Week 2</th><th>Week 3</th><th>Week 4</th><th>notes</th></tr>"+"".join(f"<tr><td>{s}</td>"+"".join(f"<td>{x}</td>" for x in m)+f"<td>{n}</td></tr>" for s,m,n in [("demo-aspen","ooo",""),("demo-birch","oo~","Week 4: link, not a file"),("demo-cedar","o\\o","Week 3: no submission"),("demo-elm","ooo",""),("demo-fir","\\\\o","Weeks 2, 3: no submission"),("demo-hazel","ooo","")])+"</table>")
page("entry-grader","Entry project checker",ILL,"<table><tr><th>student</th><th>5장 게임</th><th>6장 그림판</th><th>7장 퀴즈</th><th>titles found</th></tr>"+"".join(f"<tr><td>{s}</td>"+"".join(f"<td>{x}</td>" for x in m)+f"<td>{n}</td></tr>" for s,m,n in [("demo-aspen","ooo","3"),("demo-birch","oo\\","2"),("demo-cedar","o\\\\","1"),("demo-elm","ooo","3"),("demo-fir","\\\\\\","0")])+"</table>")
page("db-midterm-grader","Written-answer grader (AI)",ILL,"<table><tr><th>student</th><th>Q1 /5</th><th>Q2 /5</th><th>Q3 /5</th><th>AI draft comment</th><th>teacher</th></tr><tr><td>S001</td><td>5</td><td>4</td><td>3</td><td>Key missing on one entity</td><td>not checked</td></tr><tr><td>S002</td><td>4</td><td>4</td><td>5</td><td>Clear relationships</td><td>not checked</td></tr><tr><td>S003</td><td>2</td><td>unsure</td><td>3</td><td>Q2 hard to follow: read it yourself</td><td>not checked</td></tr></table><div class=c>An AI score is a draft. It is not a grade until a person has read the work.</div>")
page("db-final-grader","SQL project grader (AI)",ILL,"<table><tr><th>student</th><th>tables</th><th>keys</th><th>joins</th><th>report</th><th>AI draft /100</th><th>teacher</th></tr><tr><td>S001</td><td>15</td><td>14</td><td>12</td><td>18</td><td>86</td><td>not checked</td></tr><tr><td>S002</td><td>15</td><td>10</td><td>8</td><td>15</td><td>71</td><td>not checked</td></tr><tr><td>S003</td><td>12</td><td>12</td><td>unsure</td><td>16</td><td>–</td><td>not checked</td></tr></table><div class=c>What went wrong: long SQL files were cut off, so some JOIN marks were given for code the model never saw.</div>")
for n,m in [("attend","attendance-app"),("feedback","feedback-app"),("snapscore","snapscore-demo")]: save(S/"live"/f"{n}.png",m)
# contact sheet
fs=sorted((SITE/"assets/img/shots").glob("*.webp")); W=Image.new("RGB",(4*480,((len(fs)+3)//4)*300))
for i,f in enumerate(fs): W.paste(Image.open(f).resize((480,300)),((i%4)*480,(i//4)*300))
W.save(S/"live/sheet.png"); print(len(fs),[f.stem for f in fs],sum(f.stat().st_size for f in fs))
