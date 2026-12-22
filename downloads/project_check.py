"""Team project check: what each team repo delivered, plus the presentation ratings, as one score per team.

    python project_check.py REPOS_FOLDER project_specs/<spec>.json [--ratings ratings.csv] [--members members.csv]
                            [--final FINAL_attendance_X.xlsx] [--repos-like group-]

REPOS_FOLDER holds one folder per team repo (GitHub Classroom group assignment). For every item in the spec
(README, proposal, notebooks, report, slides ...) the tool looks for a file by name, then by what is inside it,
and gives a mark:  o  found and has real content   ~  found but thin (template, no outputs)   \\  not found.
--ratings   the feedback app's export (session, talk, team, rater_id, criterion, score, comment): the talk score.
            Your own ratings are the rater whose comments are longest; they count more than the students'.
--members   a CSV with student_id and team (the feedback app's participation export works): who is in which team.
            Commit authors are matched too (GitHub account column of the FINAL sheet) and differences are noted.
--final     write a "Project" tab into that FINAL workbook (backed up first): the team table with the marks
            (change any mark and the points follow), then one row per student with a "peer factor" cell for
            team-member feedback; the FINAL tab's Proj column looks the score up there.
Without --final it writes project_check.csv next to the repos. The screen shows counts and team labels only.
Teacher accounts (see tools/teachers.py) are never counted as team members.
"""
import csv, json, re, sys, zipfile, unicodedata, subprocess, statistics, collections, datetime, shutil
from pathlib import Path

for _d in (Path(__file__).resolve().parent, Path(__file__).resolve().parents[1]): sys.path.insert(0, str(_d))
try: from teachers import is_teacher                     # your own accounts (tools/teachers.py), never graded
except ImportError: is_teacher = lambda name: False

SKIP_DIRS = re.compile(r'(^|/)(\.git|\.venv|venv|node_modules|site-packages|__pycache__|\.ipynb_checkpoints)(/|$)', re.I)
DATA_DIRS = re.compile(r'(^|/)(data|dataset|datasets|images|img)(/|$)', re.I)

def norm(t):
    return re.sub(r'[^0-9a-z가-힣]', '', str(t or '').lower())

# ---------------------------------------------------------------- reading files
def files_of(repo):
    out = []
    for p in repo.rglob('*'):
        rel = unicodedata.normalize('NFC', p.relative_to(repo).as_posix())   # Mac file names: decomposed Hangul
        if p.is_file() and not SKIP_DIRS.search(rel): out.append((rel, p))
    return out

def text_of(p, limit=400_000):
    """Plain text of md/txt/docx/hwpx/ipynb (pdf, pptx: what can be read without extra packages)."""
    suf = p.suffix.lower()
    try:
        if suf in ('.md', '.txt', '.py', '.html'): return p.read_text(encoding='utf-8', errors='ignore')[:limit]
        if suf in ('.docx', '.hwpx', '.pptx'):
            z = zipfile.ZipFile(p); parts = [n for n in z.namelist() if re.search(r'(word/document|Contents/section\d+|ppt/slides/slide\d+)\.xml$', n)]
            return re.sub(r'<[^>]+>', ' ', ' '.join(z.read(n).decode('utf-8', 'ignore') for n in parts))[:limit]
        if suf == '.ipynb':
            nb = json.loads(p.read_text(encoding='utf-8', errors='ignore'))
            return '\n'.join(''.join(c.get('source', [])) for c in nb.get('cells', []))[:limit]
    except Exception:
        return ''
    return ''

def notebook_stats(p):
    try: nb = json.loads(p.read_text(encoding='utf-8', errors='ignore'))
    except Exception: return {'code': 0, 'outputs': 0, 'text': ''}
    code = [c for c in nb.get('cells', []) if c.get('cell_type') == 'code' and ''.join(c.get('source', [])).strip()]
    return {'code': len(code), 'outputs': sum(1 for c in code if c.get('outputs')),
            'text': '\n'.join(''.join(c.get('source', [])) for c in nb.get('cells', []))}

def git_stats(repo):
    try:
        out = subprocess.run(['git', '-C', str(repo), 'log', '--format=%an|%ae|%ad', '--date=short'], capture_output=True,
                             text=True, encoding='utf-8', errors='ignore', timeout=60).stdout.splitlines()
    except Exception:
        return {'commits': 0, 'authors': {}, 'weeks': 0}
    authors = collections.Counter(); weeks = set()
    for line in out:
        if line.count('|') < 2: continue
        an, ae, d = line.split('|', 2)
        login = re.sub(r'^\d+\+', '', ae.split('@')[0]) if 'noreply' in ae else ae.split('@')[0]
        if is_teacher(login) or is_teacher(an): continue
        authors[(an, login)] += 1
        try: weeks.add(datetime.date.fromisoformat(d.strip()).isocalendar()[:2])
        except ValueError: pass
    return {'commits': sum(authors.values()), 'authors': authors, 'weeks': len(weeks)}

# ---------------------------------------------------------------- one repo
def check_repo(repo, spec):
    fs = files_of(repo)
    names = [(rel, p) for rel, p in fs if not DATA_DIRS.search(rel.rsplit('/', 1)[0] if '/' in rel else '')]
    nbs = {rel: notebook_stats(p) for rel, p in names if p.suffix.lower() == '.ipynb'}
    tpl = set()
    if spec.get('readme_template'):
        tp = Path(spec['_dir']) / spec['readme_template']
        if tp.exists(): tpl = {norm(l) for l in tp.read_text(encoding='utf-8').splitlines() if norm(l)}
    marks, notes, used = {}, [], set()
    alltext = ' '.join(text_of(p, 60_000) for rel, p in names if p.suffix.lower() in ('.md',))
    for it in spec['items']:
        key, kind = it['key'], it.get('kind', 'file')
        name_re = re.compile(it.get('name', '$^'), re.I); ext = tuple(it.get('ext', []))
        not_re = re.compile(it['not'], re.I) if it.get('not') else None
        hits = [(rel, p) for rel, p in names if (not ext or p.suffix.lower() in ext) and name_re.search(rel)
                and not (not_re and not_re.search(rel))]
        if kind == 'readme':
            rd = [p for rel, p in fs if rel.lower() == 'readme.md'] or [p for rel, p in fs if rel.lower().endswith('readme.md')]
            if not rd: marks[key] = '\\'; continue
            lines = [norm(l) for l in rd[0].read_text(encoding='utf-8', errors='ignore').splitlines() if norm(l)]
            own = [l for l in lines if l not in tpl]
            marks[key] = 'o' if len(own) >= it.get('min_lines', 5) else '~'
            if marks[key] == '~': notes.append('README is short or still the template')
            continue
        if kind == 'notebook':
            hits = [(rel, p) for rel, p in hits if rel in nbs]
            if not hits and it.get('content'):                     # one big notebook doing several steps
                c_re = re.compile(it['content'], re.I)
                hits = [(rel, p) for rel, p in names if rel in nbs and c_re.search(nbs[rel]['text'])]
                if hits: notes.append(f"{it['label']}: inside another notebook")
            if not hits:                                          # scripts instead of notebooks
                pys = [(rel, p) for rel, p in names if p.suffix.lower() == '.py' and (name_re.search(rel) or (
                       it.get('content') and re.search(it['content'], text_of(p), re.I)))]
                if pys: marks[key] = 'o'; notes.append(f"{it['label']}: as .py scripts"); continue
            if not hits: marks[key] = '\\'; continue
            best = max(hits, key=lambda h: (nbs[h[0]]['outputs'] > 0, nbs[h[0]]['code']))
            st = nbs[best[0]]
            marks[key] = 'o' if st['code'] >= it.get('min_code', 3) and st['outputs'] > 0 else '~'
            if marks[key] == '~': notes.append(f"{it['label']}: {'not run (no outputs)' if not st['outputs'] else 'very short'}")
            continue
        if kind == 'link' or it.get('links'):
            if not hits and it.get('links') and re.search(it['links'], alltext, re.I):
                marks[key] = 'o'; notes.append(f"{it['label']}: link in a README"); continue
        if not hits and it.get('content'):                         # a file named differently: what it says
            c_re = re.compile(it['content'], re.I)
            hits = [(rel, p) for rel, p in names if (not ext or p.suffix.lower() in ext) and not (not_re and not_re.search(rel))
                    and c_re.search(text_of(p, 3000))]
            if hits: notes.append(f"{it['label']}: found by its contents (check)")
        if not hits: marks[key] = '\\'; continue
        size = max(len(text_of(p)) if p.suffix.lower() not in ('.pdf',) else p.stat().st_size // 20 for rel, p in hits)
        marks[key] = 'o' if size >= it.get('min_chars', 0) else '~'
        if marks[key] == '~': notes.append(f"{it['label']}: very short")
        if it.get('needs'):                                        # e.g. the report should name each member's role
            if not any(re.search(it['needs'], text_of(p), re.I) for rel, p in hits if p.suffix.lower() != '.pdf'):
                if all(p.suffix.lower() != '.pdf' for rel, p in hits): notes.append(it.get('needs_note', 'check'))
    extra = [rel for rel, p in names if re.search(spec.get('extra', '$^'), rel, re.I)]
    if extra: notes.append(spec.get('extra_note', 'extra work'))
    g = git_stats(repo)
    return {'marks': marks, 'notes': notes, 'extra': bool(extra), 'git': g, 'notebooks': len(nbs), 'files': len(fs)}

# ---------------------------------------------------------------- ratings
def read_ratings(path):
    rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    by_rater = collections.defaultdict(list)
    for r in rows:
        if r.get('comment', '').strip(): by_rater[r['rater_id']].append(len(r['comment']))
    teacher = max(by_rater, key=lambda k: (statistics.fmean(by_rater[k]) if len(by_rater[k]) >= 3 else 0), default=None)
    out = collections.defaultdict(lambda: {'teacher': [], 'peers': [], 'raters': set()})
    for r in rows:
        try: v = float(r['score'])
        except (TypeError, ValueError): continue
        t = out[r['team'] or r['talk']]
        (t['teacher'] if r['rater_id'] == teacher else t['peers']).append(v); t['raters'].add(r['rater_id'])
    return {k: {'teacher': statistics.fmean(v['teacher']) if v['teacher'] else None,
                'peers': statistics.fmean(v['peers']) if v['peers'] else None, 'n': len(v['raters']) - (teacher in v['raters'])}
            for k, v in out.items()}

def team_label(repo_name, labels):
    """'...-group-3' -> 'Team C' when the ratings use letters; else the repo suffix."""
    m = re.search(r'(\d+)$', repo_name)
    if m and labels and all(re.fullmatch(r'Team [A-Z]', l) for l in labels):
        return 'Team ' + chr(64 + int(m.group(1)))
    return repo_name

# ---------------------------------------------------------------- the FINAL workbook
def write_final(final, spec, teams, members, out_rows):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.utils import get_column_letter as CL
    d = Path.home() / 'ainedu-private' / 'out' / 'backups'; d.mkdir(parents=True, exist_ok=True)
    bk = d / f"{final.stem}.{datetime.datetime.now():%Y%m%d-%H%M%S}{final.suffix}"; shutil.copy2(final, bk)
    wb = openpyxl.load_workbook(final)
    if 'Project' in wb.sheetnames: del wb['Project']
    ws = wb.create_sheet('Project', 1); fin = wb['FINAL']
    items = spec['items']; P = spec.get('talk_points', 30); X = spec.get('extra_points', 5)
    bold = Font(bold=True); head = PatternFill('solid', fgColor='EDE9FE')
    ws['A1'] = ('Project: o = full points, ~ = the "~ share" below, \\ = 0 · talk = your rating (weight below) + the students\' '
                'average, out of 5, full points at "talk full at" · change any mark or number and the scores follow')
    ws['A1'].font = bold
    ws['A2'] = '~ share'; ws['B2'] = spec.get('partial', 0.75)
    ws['C2'] = 'your weight'; ws['D2'] = spec.get('teacher_weight', 0.6)
    ws['E2'] = 'talk full at'; ws['F2'] = spec.get('talk_full_at', 4.5)
    ws['G2'] = 'cap'; ws['H2'] = 100
    hdr = ['Team', 'Repo'] + [it['label'] for it in items] + ['Talk: you', 'Talk: students', 'Extra', 'Deliverables', 'Talk', 'Team score', 'Commits', 'Authors', 'Weeks', 'Notes']
    for j, v in enumerate(hdr, 1): ws.cell(3, j, v)
    for j, v in enumerate(['points', ''] + [it['points'] for it in items] + ['', '', X, sum(it['points'] for it in items), P,
                           sum(it['points'] for it in items) + P], 1): ws.cell(4, j, v)
    for c in ws[3] + ws[4]: c.font = bold; c.fill = head
    n_it = len(items); c_tt, c_tp, c_ex = 3 + n_it, 4 + n_it, 5 + n_it; c_dv, c_tk, c_ts = 6 + n_it, 7 + n_it, 8 + n_it
    first = 5
    for i, t in enumerate(teams):
        r = first + i
        ws.cell(r, 1, t['team']); ws.cell(r, 2, t['repo'])
        for j, it in enumerate(items):
            ws.cell(r, 3 + j, t['marks'].get(it['key'], '\\')).alignment = Alignment(horizontal='center')
        ws.cell(r, c_tt, round(t['talk']['teacher'], 2) if t['talk'].get('teacher') is not None else None)
        ws.cell(r, c_tp, round(t['talk']['peers'], 2) if t['talk'].get('peers') is not None else None)
        ws.cell(r, c_ex, 'o' if t['extra'] else None)
        mk = lambda j: f'{CL(3 + j)}{r}'
        ws.cell(r, c_dv, '=' + '+'.join(f'IF({mk(j)}="o",{CL(3 + j)}$4,IF({mk(j)}="~",{CL(3 + j)}$4*$B$2,0))' for j in range(n_it)))
        tt, tp = f'{CL(c_tt)}{r}', f'{CL(c_tp)}{r}'
        avg = f'IF(AND(ISNUMBER({tt}),ISNUMBER({tp})),{tt}*$D$2+{tp}*(1-$D$2),IF(ISNUMBER({tt}),{tt},IF(ISNUMBER({tp}),{tp},0)))'
        ws.cell(r, c_tk, f'=ROUND(MIN(1,{avg}/$F$2)*{CL(c_tk)}$4,1)')
        ws.cell(r, c_ts, f'=MIN($H$2,{CL(c_dv)}{r}+{CL(c_tk)}{r}+IF({CL(c_ex)}{r}="o",{CL(c_ex)}$4,0))')
        ws.cell(r, c_ts + 1, t['git']['commits']); ws.cell(r, c_ts + 2, len(t['git']['authors'])); ws.cell(r, c_ts + 3, t['git']['weeks'])
        ws.cell(r, c_ts + 4, '; '.join(t['notes']) or None)
    last_t = first + len(teams) - 1
    # students
    s0 = last_t + 3
    ws.cell(s0 - 1, 1, 'Students: Project score = Team score x peer factor (blank = 1; fill in from the team-member feedback)').font = bold
    for j, h in enumerate(['ID', 'Name', 'Team', 'Commits', 'Team score', 'Peer factor', 'Project score', 'Note'], 1):
        c = ws.cell(s0, j, h); c.font = bold; c.fill = head
    lab = {j: str(fin.cell(4, j).value or '') for j in range(1, fin.max_column + 1)}
    name_c = next((j for j, l in lab.items() if l == 'Name'), 3)
    ids = [(fin.cell(r, 2).value, fin.cell(r, name_c).value) for r in range(7, fin.max_row + 1) if fin.cell(r, 2).value]
    for k, (sid, nm) in enumerate(ids, 1):
        r = s0 + k; m = members.get(str(sid).strip(), {})
        ws.cell(r, 1, sid); ws.cell(r, 2, nm); ws.cell(r, 3, m.get('team')); ws.cell(r, 4, m.get('commits') or None)
        ws.cell(r, 5, f'=IFERROR(INDEX(${CL(c_ts)}${first}:${CL(c_ts)}${last_t},MATCH(C{r},$A${first}:$A${last_t},0)),"")')
        ws.cell(r, 7, f'=IF(E{r}="","",ROUND(MIN($H$2,E{r}*IF(F{r}="",1,F{r})),1))')
        ws.cell(r, 8, m.get('note'))
    s1 = s0 + len(ids)
    # look: marks
    rng = f'C{first}:{CL(2 + n_it)}{last_t}'
    for mark, rgb in (('o', 'BBF7D0'), ('~', 'FEF08A'), ('\\', 'FBCFE8')):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'C{first}="{mark}"'], fill=PatternFill('solid', fgColor=rgb)))
    for j in range(1, c_ts + 5): ws.column_dimensions[CL(j)].width = 9
    ws.column_dimensions['A'].width = 11; ws.column_dimensions['B'].width = 12; ws.column_dimensions[CL(c_ts + 4)].width = 60
    # FINAL: Proj points from here
    proj = max((j for j, l in lab.items() if l == 'Proj'), default=None)
    n = 0
    if proj:
        for r in range(7, fin.max_row + 1):
            if not fin.cell(r, 2).value: break
            fin.cell(r, proj, f'=IFERROR(INDEX(Project!$G${s0 + 1}:$G${s1},MATCH(B{r},Project!$A${s0 + 1}:$A${s1},0)),"")'); n += 1
    wb.save(final)
    return bk, n

# ---------------------------------------------------------------- main
def main():
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); return
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    root, spec_p = Path(a[0]), Path(a[1])
    spec = json.loads(spec_p.read_text(encoding='utf-8')); spec['_dir'] = str(spec_p.parent)
    like = opt('--repos-like', '')
    repos = sorted([p for p in root.iterdir() if p.is_dir() and like in p.name and not is_teacher(p.name)],
                   key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', p.name)])
    ratings = read_ratings(opt('--ratings')) if opt('--ratings') else {}
    labels = sorted(ratings)
    teams = []
    for repo in repos:
        r = check_repo(repo, spec)
        r['team'] = team_label(repo.name, labels); r['repo'] = re.sub(r'.*?((group|team)-?\d+)$', r'\1', repo.name)
        r['talk'] = ratings.get(r['team'], {})
        if ratings and not r['talk']: r['notes'].append('no talk rating')
        teams.append(r)
    # members: the CSV's team, checked against commit authors
    members = {}
    if opt('--members'):
        for row in csv.DictReader(open(opt('--members'), encoding='utf-8-sig')):
            sid = (row.get('student_id') or row.get('id') or '').strip()
            if sid: members[sid] = {'team': (row.get('team') or '').strip() or None}
    if opt('--final'):
        import openpyxl
        fw = openpyxl.load_workbook(opt('--final'), read_only=True)['FINAL']
        rows = list(fw.iter_rows(values_only=True))
        lab = [str(v or '') for v in rows[3]]
        keys = {}
        tcol = next((j for j, l in enumerate(lab) if l.lower() in ('team', '팀', '조')), None)
        for row in rows[6:]:
            if not row[1]: break
            if tcol is not None and row[tcol]:                   # your own Team column wins
                v = str(row[tcol]).strip(); v = re.sub(r'^(team\s*)?([A-Za-z])조?$', lambda m: 'Team ' + m.group(2).upper(), v, flags=re.I)
                members.setdefault(str(row[1]).strip(), {})['team'] = v
            for j, l in enumerate(lab):
                if l in ('Name', 'GitHub', 'Account 2', 'Account') and row[j]:
                    keys[norm(str(row[j]).split('(')[0])] = str(row[1]).strip()
        for t in teams:
            for (an, login), n in t['git']['authors'].items():
                sid = keys.get(norm(login)) or keys.get(norm(an))
                if not sid: continue
                m = members.setdefault(sid, {'team': None})
                m['commits'] = m.get('commits', 0) + n
                if not m['team']: m['team'] = t['team']; m['note'] = 'team from commits'
                elif m['team'] != t['team']: m['note'] = f"commits in {t['team']}'s repo: check the team"
    marks = collections.Counter(v for t in teams for v in t['marks'].values())
    print(f"{len(teams)} team repos: marks o {marks['o']}, ~ {marks['~']}, \\ {marks['\\']}; "
          f"talk ratings for {sum(1 for t in teams if t['talk'])}; extra work in {sum(t['extra'] for t in teams)}")
    for it in spec['items']:
        c = collections.Counter(t['marks'].get(it['key']) for t in teams)
        print(f"  {it['label']:<14} o {c['o']:2}  ~ {c['~']:2}  \\ {c['\\']:2}")
    if opt('--final'):
        bk, n = write_final(Path(opt('--final')), spec, teams, members, None)
        print(f"Project tab written; FINAL Proj cells linked for {n} students; members with a team {sum(1 for m in members.values() if m.get('team'))}, "
              f"to check {sum(1 for m in members.values() if 'check' in (m.get('note') or ''))}; backup in {bk.parent}")
    else:
        out = root / 'project_check.csv'
        with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh); w.writerow(['team', 'repo'] + [it['key'] for it in spec['items']] + ['talk_teacher', 'talk_peers', 'extra', 'commits', 'notes'])
            for t in teams:
                w.writerow([t['team'], t['repo']] + [t['marks'].get(it['key']) for it in spec['items']]
                           + [t['talk'].get('teacher'), t['talk'].get('peers'), t['extra'], t['git']['commits'], '; '.join(t['notes'])])
        print(f'-> {out}')
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'attendance'))
        from attendance_compare import record_run
        record_run('project_check', near=root, repos=len(teams), files=sum(t['files'] for t in teams))
    except Exception:
        pass

if __name__ == '__main__':
    main()
