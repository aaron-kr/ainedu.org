"""Team project check: what each team repo delivered, plus the presentation ratings, as one score per team.

    python project_check.py REPOS_FOLDER project_specs/<spec>.json [--ratings ratings.csv] [--members members.csv]
                            [--final FINAL_attendance_X.xlsx] [--repos-like group-]

REPOS_FOLDER holds one folder per team repo (GitHub Classroom group assignment). For every item in the spec
(README, proposal, notebooks, report, slides ...) the tool looks for a file by name, then by what is inside it,
and gives it points (a share of the part's full points, from the evidence; you can type over any of them):
    not found = 0 · found = at least half · more for length (reports, slides, proposal: characters against
    "min_chars"), README lines of your own (not the template), notebook code cells, cells that were run
    (outputs) and the techniques the spec expects (e.g. GridSearchCV for tuning); .py scripts instead of a
    notebook count 85%. Half points are rounded to 0.5. The old marks (o / ~ / \\) still work if you type them.
--ratings   the feedback app's export (session, talk, team, rater_id, criterion, score, comment): the talk score.
            Your own ratings are the rater whose comments are longest; they count more than the students'.
--members   a CSV with student_id and team (the feedback app's participation export works): who is in which team.
            Commit authors are matched too (GitHub account column of the FINAL sheet) and differences are noted.
--feedback  the team-member feedback form (Google Forms responses .xlsx/.csv: per member a name, a 1-5 contribution
            score, deadlines/communication, tasks, comments; member #1 = the student answering). Writes a "Peer" tab:
            the average score each student got from teammates (self ratings shown, not counted) and a peer factor
            = min(1, average / "full at"), which the Project tab uses. Names in the answers also place students who
            had no team yet. --feedback-filter 오후 keeps only the answers whose class column contains that text.
--final     write a "Project" tab into that FINAL workbook (backed up first): the team table with points per part
            (change any of them and the scores follow), then one row per student: team score x peer factor =
            Project score (column G), which the FINAL tab's Proj column looks up by student number.
Did nothing:  a student whose teammates rate them 1.5 or lower, or describe them as doing nothing, is marked
            "y" in the Inactive column (type y yourself for others, or clear it). Their peer factor is then at
            most the "inactive: factor at most" cell (0.3): they do not get the work their teammates did.
            "teammates lose" (0 by default) takes that many points off the other members of such a team, if you
            want to count not involving them; it never applies to the inactive student.
Running again keeps what you changed in the Project tab (points or marks, talk numbers, teams, peer factors,
Inactive marks you typed). Project notes go into the FINAL Note column ("project: ...").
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
    marks, notes, used, q = {}, [], set(), {}         # q: share of the part's points (0-1) from the evidence
    alltext = ' '.join(text_of(p, 60_000) for rel, p in names if p.suffix.lower() in ('.md',))
    for it in spec['items']:
        key, kind = it['key'], it.get('kind', 'file')
        name_re = re.compile(it.get('name', '$^'), re.I); ext = tuple(it.get('ext', []))
        not_re = re.compile(it['not'], re.I) if it.get('not') else None
        hits = [(rel, p) for rel, p in names if (not ext or p.suffix.lower() in ext) and name_re.search(rel)
                and not (not_re and not_re.search(rel))]
        if kind == 'readme':
            rd = [p for rel, p in fs if rel.lower() == 'readme.md'] or [p for rel, p in fs if rel.lower().endswith('readme.md')]
            if not rd: marks[key] = '\\'; q[key] = 0; continue
            lines = [norm(l) for l in rd[0].read_text(encoding='utf-8', errors='ignore').splitlines() if norm(l)]
            own = [l for l in lines if l not in tpl]
            marks[key] = 'o' if len(own) >= it.get('min_lines', 5) else '~'
            q[key] = (0.7 + 0.3 * min(1, len(own) / 20)) if marks[key] == 'o' else 0.4 + 0.04 * len(own)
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
                if pys: marks[key] = 'o'; q[key] = 0.85; notes.append(f"{it['label']}: as .py scripts"); continue
            if not hits: marks[key] = '\\'; q[key] = 0; continue
            best = max(hits, key=lambda h: (nbs[h[0]]['outputs'] > 0, nbs[h[0]]['code']))
            st = nbs[best[0]]
            marks[key] = 'o' if st['code'] >= it.get('min_code', 3) and st['outputs'] > 0 else '~'
            tech = bool(it.get('content') and re.search(it['content'], st['text'], re.I))
            qq = 0.5 + 0.2 * (st['outputs'] > 0) + 0.2 * min(1, st['code'] / (4 * it.get('min_code', 3))) + 0.1 * tech
            q[key] = min(qq, 0.6) if not st['outputs'] else qq
            if marks[key] == '~': notes.append(f"{it['label']}: {'not run (no outputs)' if not st['outputs'] else 'very short'}")
            continue
        if kind == 'link' or it.get('links'):
            if not hits and it.get('links') and re.search(it['links'], alltext, re.I):
                marks[key] = 'o'; q[key] = 0.8; notes.append(f"{it['label']}: link in a README"); continue
        if not hits and it.get('content'):                         # a file named differently: what it says
            c_re = re.compile(it['content'], re.I)
            hits = [(rel, p) for rel, p in names if (not ext or p.suffix.lower() in ext) and not (not_re and not_re.search(rel))
                    and c_re.search(text_of(p, 3000))]
            if hits: notes.append(f"{it['label']}: found by its contents (check)")
        if not hits: marks[key] = '\\'; q[key] = 0; continue
        size = max(len(text_of(p)) if p.suffix.lower() not in ('.pdf',) else p.stat().st_size // 20 for rel, p in hits)
        marks[key] = 'o' if size >= it.get('min_chars', 0) else '~'
        q[key] = 0.6 + 0.4 * min(1, size / max(it.get('min_chars', 0), 1500))
        if marks[key] == '~': notes.append(f"{it['label']}: very short")
        if it.get('needs'):                                        # e.g. the report should name each member's role
            if not any(re.search(it['needs'], text_of(p), re.I) for rel, p in hits if p.suffix.lower() != '.pdf'):
                if all(p.suffix.lower() != '.pdf' for rel, p in hits):
                    notes.append(it.get('needs_note', 'check')); q[key] = max(0.5, q[key] - 0.05)
    extra = [rel for rel, p in names if re.search(spec.get('extra', '$^'), rel, re.I)]
    if extra: notes.append(spec.get('extra_note', 'extra work'))
    g = git_stats(repo)
    pts = {it['key']: round(min(1, q.get(it['key'], 0)) * it['points'] * 2) / 2 for it in spec['items']}
    return {'marks': marks, 'pts': pts, 'notes': notes, 'extra': bool(extra), 'git': g, 'notebooks': len(nbs), 'files': len(fs)}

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

# ---------------------------------------------------------------- team-member feedback
def name_key(t):
    return re.sub(r'[^가-힣a-z]', '', str(t or '').lower())

def read_feedback(path, roster, filt=None):
    """roster: {student_id: name}. Returns ({sid: {'got': [(score, comm, tasks, comment)], 'self': score}},
    teams_named: [[sid, ...] per answer, rater first], counts)."""
    if str(path).lower().endswith('.csv'):
        rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    else:
        import openpyxl
        rows = [list(r) for r in openpyxl.load_workbook(path, read_only=True).worksheets[0].iter_rows(values_only=True)]
    hdr = [str(h or '') for h in rows[0]]
    cls_c = next((j for j, h in enumerate(hdr) if re.search(r'오전|오후|class|반$', h, re.I)), None)
    team_c = next((j for j, h in enumerate(hdr) if re.search(r'팀 이름|team name', h, re.I)), None)
    members = []                                          # per member: {'name': col, 'score': col, ...}
    for j, h in enumerate(hdr):
        if re.search(r'(멤버|member)\s*#?\s*\d+.*(이름|name)', h, re.I): members.append({'name': j}); continue
        if not members: continue
        m = members[-1]
        for k, pat in (('score', r'기여|contribut|1\s*[~-]\s*5'), ('comm', r'마감|deadline|소통|communicat'),
                       ('tasks', r'업무|task|무엇|what'), ('comment', r'추가|피드백|feedback|comment')):
            if k not in m and re.search(pat, h, re.I): m[k] = j; break
    keys = collections.defaultdict(list)
    for sid, nm in roster.items():
        if name_key(nm): keys[name_key(nm)].append(sid)
    def match(t):
        k = name_key(t)
        if len(k) < 2: return None
        if len(keys.get(k, [])) == 1: return keys[k][0]
        near = {sid for kk, ids in keys.items() for sid in ids if len(ids) == 1 and len(kk) >= 2 and (kk in k or k in kk)}
        return near.pop() if len(near) == 1 else None
    latest = {}; counts = collections.Counter()
    for r in rows[1:]:
        if not any(r): continue
        if filt and cls_c is not None and filt not in str(r[cls_c] or ''): counts['other class'] += 1; continue
        people = []
        for m in members:
            nm = r[m['name']] if m['name'] < len(r) else None
            if not nm or name_key(nm) in ('x', ''): continue
            sid = match(nm); counts['names'] += 1
            if not sid: counts['names not matched'] += 1; continue
            g = lambda k: r[m[k]] if k in m and m[k] < len(r) else None
            try: sc = float(g('score'))
            except (TypeError, ValueError): sc = None
            people.append((sid, sc, str(g('comm') or '').strip(), str(g('tasks') or '').strip(), str(g('comment') or '').strip()))
        if not people: counts['answers not matched'] += 1; continue
        rater = people[0][0]
        if rater in latest: counts['repeat answers (latest kept)'] += 1
        latest[rater] = (people, str(r[team_c] or '') if team_c is not None else '')
    out = collections.defaultdict(lambda: {'got': [], 'self': None, 'raters': []})
    groups = []
    for rater, (people, tname) in latest.items():
        groups.append(([p[0] for p in people], tname))
        for k, (sid, sc, comm, tasks, com) in enumerate(people):
            if sid == rater: out[sid]['self'] = sc; continue
            if sc is not None: out[sid]['got'].append((sc, comm, tasks, com)); out[sid]['raters'].append(rater)
    counts['answers'] = len(latest)
    return out, groups, counts

def team_label(repo_name, labels):
    """'...-group-3' -> 'Team C' when the ratings use letters; else the repo suffix."""
    m = re.search(r'(\d+)$', repo_name)
    if m and labels and all(re.fullmatch(r'Team [A-Z]', l) for l in labels):
        return 'Team ' + chr(64 + int(m.group(1)))
    return repo_name

# ---------------------------------------------------------------- the FINAL workbook
def old_project(wb):
    """What you changed in the Project tab last time: team marks and talk numbers, student teams and peer factors."""
    if 'Project' not in wb.sheetnames: return {}, {}
    ws = wb['Project']; hdr = {str(ws.cell(3, j).value or ''): j for j in range(1, ws.max_column + 1)}
    teams, studs, r = {}, {}, 5
    while ws.cell(r, 1).value:
        teams[str(ws.cell(r, 1).value)] = {h: ws.cell(r, j).value for h, j in hdr.items()
                                           if h and not hasattr(ws.cell(r, j).value, 'text') and not str(ws.cell(r, j).value or '').startswith('=')}
        r += 1
    for rr in range(r, ws.max_row + 1):
        if str(ws.cell(rr, 1).value or '') == 'ID':
            for r2 in range(rr + 1, ws.max_row + 1):
                sid = str(ws.cell(r2, 1).value or '').strip()
                if not sid: continue
                f = ws.cell(r2, 6).value
                tm = ws.cell(r2, 3).value
                ina = str(ws.cell(r2, 9).value or '').strip().lower()
                studs[sid] = {'team': None if hasattr(tm, 'text') or str(tm or '').startswith('=') else tm, 'peer': f if isinstance(f, (int, float)) else None,
                              'inactive': ina if ina in ('y', 'n') else None}
            break
    return teams, studs

def write_peer(wb, roster, fb, members, spec):
    from openpyxl.styles import Font, PatternFill, Alignment
    if 'Peer' in wb.sheetnames: del wb['Peer']
    ws = wb.create_sheet('Peer', 2); bold = Font(bold=True); head = PatternFill('solid', fgColor='E0F2FE')
    ws['A1'] = ('Team-member feedback: average contribution score (1-5) each student got from teammates; own rating shown, '
                'not counted · peer factor = max(lowest, min(1, average / full at)); blank = no ratings yet (counts as 1) · '
                'type over a factor to change it'); ws['A1'].font = bold
    ws['A2'] = 'full at'; ws['B2'] = spec.get('peer_full_at', 3.5); ws['C2'] = 'lowest'; ws['D2'] = spec.get('peer_lowest', 0)
    hdr = ['ID', 'Name', 'Team', 'Ratings', 'Average', 'Lowest', 'Self', 'Not on time', 'Peer factor', 'What they did (teammates)', 'Comments']
    for j, h in enumerate(hdr, 1): c = ws.cell(3, j, h); c.font = bold; c.fill = head
    r = 4
    for sid, nm in roster.items():
        f = fb.get(sid, {'got': [], 'self': None}); got = f['got']
        sc = [g[0] for g in got]
        ws.cell(r, 1, sid); ws.cell(r, 2, nm); ws.cell(r, 3, members.get(sid, {}).get('team'))
        ws.cell(r, 4, len(sc)); ws.cell(r, 5, round(statistics.fmean(sc), 2) if sc else None); ws.cell(r, 6, min(sc) if sc else None)
        ws.cell(r, 7, f['self']); ws.cell(r, 8, sum(1 for g in got if g[1] and not g[1].startswith('네') and g[1].lower() not in ('yes', 'y')) or None)
        ws.cell(r, 9, f'=IF(D{r}=0,"",ROUND(MAX($D$2,MIN(1,E{r}/$B$2)),2))')
        ws.cell(r, 10, ' | '.join(g[2] for g in got if g[2]) or None); ws.cell(r, 11, ' | '.join(g[3] for g in got if g[3] and not re.fullmatch(r'(없|아니|no|x|-).{0,5}', g[3], re.I)) or None)
        r += 1
    for c, w in zip('ABCDEFGHIJK', (11, 10, 8, 7, 7, 7, 6, 8, 8, 60, 60)): ws.column_dimensions[c].width = w
    ws.freeze_panes = 'C4'
    return r - 4

def write_final(final, spec, teams, members, fb=None):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.utils import get_column_letter as CL
    d = Path.home() / 'ainedu-private' / 'out' / 'backups'; d.mkdir(parents=True, exist_ok=True)
    bk = d / f"{final.stem}.{datetime.datetime.now():%Y%m%d-%H%M%S}{final.suffix}"; shutil.copy2(final, bk)
    wb = openpyxl.load_workbook(final)
    old_t, old_s = old_project(wb)
    kept = 0
    share = spec.get('partial', 0.75)
    for t in teams:                                         # your points, marks and talk numbers win over a fresh check
        o = old_t.get(t['team'], {})
        for it in spec['items']:
            v = o.get(it['label']); k = it['key']
            if v in ('o', '~', '\\') and v != t['marks'].get(k):          # a mark you changed (older Project tabs)
                t['pts'][k] = {'o': it['points'], '~': it['points'] * share, '\\': 0}[v]; kept += 1
            elif isinstance(v, (int, float)) and abs(v - t['pts'].get(k, 0)) > 0.01:   # points you typed
                t['pts'][k] = v; kept += 1
        for h, k in (('Talk: you', 'teacher'), ('Talk: students', 'peers')):
            v = o.get(h)
            if isinstance(v, (int, float)) and (t['talk'].get(k) is None or abs(v - t['talk'][k]) > 0.005):
                t['talk'] = dict(t['talk'], **{k: v}); kept += 1
        if 'Extra' in o: t['extra'] = o.get('Extra') == 'o'
    for sid, o in old_s.items():
        m = members.setdefault(sid, {'team': None})
        if o['team'] and o['team'] != m.get('team'): m['team'] = o['team']; m['note'] = m.get('note'); kept += 1
        if o['peer'] is not None: m['peer'] = o['peer']; kept += 1
        if o.get('inactive'): m['inactive'] = o['inactive']; m['inactive_typed'] = True
    if 'Project' in wb.sheetnames: del wb['Project']
    ws = wb.create_sheet('Project', 1); fin = wb['FINAL']
    items = spec['items']; P = spec.get('talk_points', 30); X = spec.get('extra_points', 5)
    bold = Font(bold=True); head = PatternFill('solid', fgColor='EDE9FE')
    ws['A1'] = ('Project: points per part from the repo (type over any number; o / ~ / \\ also work: full, "~ share", 0) · '
                'talk = your rating (weight below) + the students\' average, out of 5, full points at "talk full at" · '
                'students: team score x peer factor; Inactive "y" caps the factor; type n to clear an automatic y')
    ws['A1'].font = bold
    ws['A2'] = '~ share'; ws['B2'] = spec.get('partial', 0.75)
    ws['C2'] = 'your weight'; ws['D2'] = spec.get('teacher_weight', 0.6)
    ws['E2'] = 'talk full at'; ws['F2'] = spec.get('talk_full_at', 4.5)
    ws['G2'] = 'cap'; ws['H2'] = 100
    ws['I2'] = 'inactive: factor at most'; ws['J2'] = spec.get('inactive_factor', 0.3)
    ws['K2'] = 'teammates lose'; ws['L2'] = spec.get('teammate_penalty', 0)
    hdr = ['Team', 'Repo'] + [it['label'] for it in items] + ['Talk: you', 'Talk: students', 'Extra', 'Deliverables', 'Talk', 'Team score', 'Commits', 'Authors', 'Weeks', 'Notes']
    hdr += [f"{it['label']} pts" for it in items] + ['Talk pts', 'Extra pts']        # what the FINAL tab looks up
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
            ws.cell(r, 3 + j, t['pts'].get(it['key'], 0)).alignment = Alignment(horizontal='center')
        ws.cell(r, c_tt, round(t['talk']['teacher'], 2) if t['talk'].get('teacher') is not None else None)
        ws.cell(r, c_tp, round(t['talk']['peers'], 2) if t['talk'].get('peers') is not None else None)
        ws.cell(r, c_ex, 'o' if t['extra'] else None)
        mk = lambda j: f'{CL(3 + j)}{r}'
        val = lambda j: (f'IF(ISNUMBER({mk(j)}),MIN({CL(3 + j)}$4,{mk(j)}),IF({mk(j)}="o",{CL(3 + j)}$4,'
                         f'IF({mk(j)}="~",{CL(3 + j)}$4*$B$2,0)))')
        ws.cell(r, c_dv, '=' + '+'.join(val(j) for j in range(n_it)))
        tt, tp = f'{CL(c_tt)}{r}', f'{CL(c_tp)}{r}'
        avg = f'IF(AND(ISNUMBER({tt}),ISNUMBER({tp})),{tt}*$D$2+{tp}*(1-$D$2),IF(ISNUMBER({tt}),{tt},IF(ISNUMBER({tp}),{tp},0)))'
        ws.cell(r, c_tk, f'=ROUND(MIN(1,{avg}/$F$2)*{CL(c_tk)}$4,1)')
        ws.cell(r, c_ts, f'=MIN($H$2,{CL(c_dv)}{r}+{CL(c_tk)}{r}+IF({CL(c_ex)}{r}="o",{CL(c_ex)}$4,0))')
        ws.cell(r, c_ts + 1, t['git']['commits']); ws.cell(r, c_ts + 2, len(t['git']['authors'])); ws.cell(r, c_ts + 3, t['git']['weeks'])
        ws.cell(r, c_ts + 4, '; '.join(t['notes']) or None)
        c_p = c_ts + 5
        for j in range(n_it):
            ws.cell(r, c_p + j, '=' + val(j))
        ws.cell(r, c_p + n_it, f'={CL(c_tk)}{r}')
        ws.cell(r, c_p + n_it + 1, f'=IF({CL(c_ex)}{r}="o",{CL(c_ex)}$4,0)')
    last_t = first + len(teams) - 1
    # students
    s0 = last_t + 3
    ws.cell(s0 - 1, 1, 'Students: Project score = Team score x peer factor (blank = 1; from the Peer tab when there is feedback, '
                       'or type your own)').font = bold
    for j, h in enumerate(['ID', 'Name', 'Team', 'Commits', 'Team score', 'Peer factor', 'Project score', 'Note', 'Inactive'], 1):
        c = ws.cell(s0, j, h); c.font = bold; c.fill = head
    lab = {j: str(fin.cell(4, j).value or '') for j in range(1, fin.max_column + 1)}
    name_c = next((j for j, l in lab.items() if l == 'Name'), 3)
    ids = [(fin.cell(r, 2).value, fin.cell(r, name_c).value) for r in range(7, fin.max_row + 1) if fin.cell(r, 2).value]
    has_peer = bool(fb)
    if has_peer: write_peer(wb, {str(a).strip(): b for a, b in ids}, fb, members, spec)
    NOTHING = re.compile(r"nothing|did ?n[o']t (do|help|contribut|work|participat)|no contribution|never (came|helped|joined)|"
                         r"아무것도|안 ?했|하지 않|참여(하지|를? ?안)|기여(하지|가 없|도 없)|도움이 ?안", re.I)
    s_first, s_last = s0 + 1, s0 + len(ids)
    for k, (sid, nm) in enumerate(ids, 1):
        r = s0 + k; m = members.get(str(sid).strip(), {})
        ws.cell(r, 1, sid); ws.cell(r, 2, nm); ws.cell(r, 3, m.get('team')); ws.cell(r, 4, m.get('commits') or None)
        if m.get('peer') is not None: ws.cell(r, 6, m['peer'])
        elif has_peer: ws.cell(r, 6, f'=IFERROR(IF(INDEX(Peer!$I:$I,MATCH(A{r},Peer!$A:$A,0))="","",INDEX(Peer!$I:$I,MATCH(A{r},Peer!$A:$A,0))),"")')
        ws.cell(r, 5, f'=IFERROR(INDEX(${CL(c_ts)}${first}:${CL(c_ts)}${last_t},MATCH(C{r},$A${first}:$A${last_t},0)),"")')
        got = (fb or {}).get(str(sid).strip(), {}).get('got', [])
        ina = m.get('inactive')
        if ina is None and got:
            avg = statistics.fmean(g[0] for g in got)
            if avg <= 1.5 or any(NOTHING.search(' '.join(str(x or '') for x in g[2:4])) for g in got): ina = 'y'
        ws.cell(r, 9, ina)
        f_ = f'IF(F{r}="",1,F{r})'
        pen = f'IF(AND(I{r}<>"y",C{r}<>"",COUNTIFS($C${s_first}:$C${s_last},C{r},$I${s_first}:$I${s_last},"y")>0),$L$2,0)'
        ws.cell(r, 7, f'=IF(E{r}="","",ROUND(MAX(0,MIN($H$2,E{r}*IF(I{r}="y",MIN($J$2,{f_}),{f_}))-{pen}),1))')
        ws.cell(r, 8, '; '.join(x for x in [m.get('note'), 'inactive: teammates say they did (almost) nothing' if ina == 'y' and not m.get('inactive_typed') else None] if x) or None)
    s1 = s0 + len(ids)
    # look: marks
    rng = f'C{first}:{CL(2 + n_it)}{last_t}'
    for mark, rgb in (('o', 'BBF7D0'), ('~', 'FEF08A'), ('\\', 'FBCFE8')):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'C{first}="{mark}"'], fill=PatternFill('solid', fgColor=rgb)))
    for cond, rgb in ((f'AND(ISNUMBER(C{first}),C{first}=0)', 'FBCFE8'), (f'AND(ISNUMBER(C{first}),C{first}<C$4)', 'FEF08A'),
                      (f'AND(ISNUMBER(C{first}),C{first}>=C$4)', 'BBF7D0')):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[cond], fill=PatternFill('solid', fgColor=rgb), stopIfTrue=True))
    ws.conditional_formatting.add(f'I{s_first}:I{s_last}', FormulaRule(formula=[f'I{s_first}="y"'], fill=PatternFill('solid', fgColor='FCA5A5')))
    for j in range(1, c_ts + 8 + n_it): ws.column_dimensions[CL(j)].width = 9
    ws.column_dimensions['A'].width = 11; ws.column_dimensions['B'].width = 12; ws.column_dimensions[CL(c_ts + 4)].width = 60
    # FINAL: Proj points from here
    proj = max((j for j, l in lab.items() if l == 'Proj'), default=None)
    n = 0
    note_c = max((j for j, l in lab.items() if l == 'Note'), default=None)
    by_team = {t['team']: t for t in teams}
    if note_c:                                            # "project: ..." in the FINAL Note column (replaced every run)
        for r in range(7, fin.max_row + 1):
            sid = str(fin.cell(r, 2).value or '').strip()
            if not sid: break
            m = members.get(sid, {}); t = by_team.get(m.get('team')); f = (fb or {}).get(sid, {}).get('got', [])
            bits = []
            if t: bits.append(m['team'] + (': ' + ', '.join(t['notes']) if t['notes'] else ''))
            else: bits.append('no team')
            if m.get('note'): bits.append(m['note'])
            if f: bits.append(f"teammates rated {statistics.fmean(g[0] for g in f):.1f}/5 ({len(f)})")
            elif fb: bits.append('no teammate ratings yet')
            old = [x for x in str(fin.cell(r, note_c).value or '').split('; ') if x and not x.startswith('project:')]
            fin.cell(r, note_c, '; '.join(old + ['project: ' + ' · '.join(bits)]))
    if proj:                                              # same whole-column lookup final_sheet.py writes
        for r in range(7, fin.max_row + 1):
            if not fin.cell(r, 2).value: break
            look = f"INDEX('Project'!$G:$G,MATCH($B{r},'Project'!$A:$A,0))"
            fin.cell(r, proj, f'=IFERROR(IF(ISNUMBER({look}),{look},""),"")'); n += 1
    wb.save(final)
    return bk, n, kept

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
            if tcol is not None and row[tcol] and not str(row[tcol]).startswith('='):   # your own typed Team column wins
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
    fb = {}
    if opt('--feedback') and opt('--final'):
        import openpyxl
        fw = openpyxl.load_workbook(opt('--final'), read_only=True)['FINAL']
        rows = list(fw.iter_rows(values_only=True)); lab = [str(v or '') for v in rows[3]]
        nc = lab.index('Name') if 'Name' in lab else 2
        roster = {str(r[1]).strip(): r[nc] for r in rows[6:] if r[1]}
        fb, groups, cnt = read_feedback(opt('--feedback'), roster, opt('--feedback-filter'))
        placed = 0
        for sids, tname in groups:                       # one answer = one team: place students without a team
            known = collections.Counter(members.get(x, {}).get('team') for x in sids if members.get(x, {}).get('team'))
            team = known.most_common(1)[0][0] if known else None
            if not team:
                mm = re.search(r'(?:team\s*)?\b([A-Za-z])(?:조|\b)', tname, re.I) or re.search(r'([A-Za-z])조', tname)
                team = 'Team ' + mm.group(1).upper() if mm else None
            for x in sids:
                m = members.setdefault(x, {'team': None})
                if team and not m.get('team'): m['team'] = team; m['note'] = 'team from the feedback form'; placed += 1
                elif team and m['team'] != team: m['note'] = f'feedback names them with {team}: check the team'
        print(f"feedback: {cnt['answers']} answers used ({cnt['other class']} from the other class), names {cnt['names']} "
              f"({cnt['names not matched']} not matched), repeats {cnt['repeat answers (latest kept)']}; "
              f"students rated {sum(1 for v in fb.values() if v['got'])}; placed in a team {placed}")
    marks = collections.Counter(v for t in teams for v in t['marks'].values())
    print(f"{len(teams)} team repos: marks o {marks['o']}, ~ {marks['~']}, \\ {marks['\\']}; "
          f"talk ratings for {sum(1 for t in teams if t['talk'])}; extra work in {sum(t['extra'] for t in teams)}")
    for it in spec['items']:
        c = collections.Counter(t['marks'].get(it['key']) for t in teams)
        pv = [t['pts'].get(it['key'], 0) for t in teams]
        print(f"  {it['label']:<14} o {c['o']:2}  ~ {c['~']:2}  \\ {c['\\']:2}   points: average {statistics.fmean(pv) if pv else 0:.1f} of {it['points']}, lowest {min(pv, default=0)}")
    if opt('--final'):
        bk, n, kept = write_final(Path(opt('--final')), spec, teams, members, fb)
        print(f"Project tab written (kept {kept} of your changes); FINAL project cells for {n} students; members with a team {sum(1 for m in members.values() if m.get('team'))}, "
              f"to check {sum(1 for m in members.values() if 'check' in (m.get('note') or ''))}; backup in {bk.parent}")
    else:
        out = root / 'project_check.csv'
        with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh); w.writerow(['team', 'repo'] + [it['key'] for it in spec['items']] + ['talk_teacher', 'talk_peers', 'extra', 'commits', 'notes'])
            for t in teams:
                w.writerow([t['team'], t['repo']] + [t['pts'].get(it['key']) for it in spec['items']]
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
