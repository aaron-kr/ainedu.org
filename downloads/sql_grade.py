"""SQL grading for GitHub Classroom repos: exam practicals (run the SQL, score it) and weekly homework (count files).

    # exams: run each student's SQL file on a local MySQL / MariaDB and score it against a spec + reference solution
    python sql_grade.py exam  REPOS_FOLDER sql_specs/<exam>.json [--prefix db-files-] [--port 3399]
    # homework: count real SQL files per repo (the most common count = 100%) and ERD images
    python sql_grade.py homework REPOS_FOLDER --start 2026-09-02 [--prefix ...] [--min-lines 10] [--grace-days 28]

REPOS_FOLDER holds one folder per student repo (<prefix><github account>), as the classroom collector leaves them.
account_fixes.csv in REPOS_FOLDER (kind,account,id) adds the student number to each row, so final_sheet.py can use it.

exam writes  <REPOS_FOLDER>/sql_exam_<spec name>.csv   account, id, score, one column per problem, file, images, notes
homework     <REPOS_FOLDER>/sql_homework.csv            account, id, SQL1..SQLn, ERD, files, late, short, notes
The screen shows counts only; file and folder names (they hold 학번_이름) are never printed.

Exam spec (JSON): the file to look for (words in the SQL, folder names), where it must be (folder + penalty),
the reference solution, and checks: db, column, fk, state, output, view, alias, comment, images (see sql_specs/).
"output" checks look for a result the student's file actually printed; "state" checks compare the final tables with
the reference. The SQL runs on a throwaway local server: start one first (see README), never a real database.
Statements that touch users, privileges, files or the server are skipped and noted.
"""
import csv, json, re, sys, hashlib, subprocess, statistics, datetime, collections, decimal
from pathlib import Path

SKIP_RE = re.compile(r'^\s*(create|drop|alter|rename)\s+user\b|^\s*(grant|revoke|shutdown|kill|install|uninstall|flush|purge)\b'
                     r'|into\s+(out|dump)file|load\s+data|load_file\s*\(|^\s*drop\s+database\s+(if\s+exists\s+)?`?(mysql|sys|information_schema|performance_schema)\b'
                     r'|^\s*set\s+(global|persist)|^\s*source\b|^\s*system\b|^\s*\\\\!', re.I | re.S)
SYSTEM_DBS = {'mysql', 'sys', 'information_schema', 'performance_schema', 'test'}

def read_text(p):
    b = Path(p).read_bytes()
    for enc in ('utf-8-sig', 'utf-16', 'cp949'):
        try:
            t = b.decode(enc)
            if enc != 'utf-16' or b[:2] in (b'\xff\xfe', b'\xfe\xff'): return t
        except UnicodeDecodeError: pass
    return b.decode('utf-8', 'ignore')

def split_sql(text):
    """Statements in order, comments removed, DELIMITER understood. Returns [(statement, comment_text_before)]."""
    out, buf, i, n, delim, quote = [], [], 0, len(text), ';', None
    while i < n:
        if quote is None and (i == 0 or text[i - 1] == '\n'):
            m = re.match(r'[ \t]*delimiter[ \t]+(\S+)[ \t]*(\r?\n|$)', text[i:], re.I)
            if m: delim = m.group(1); i += m.end(); continue
        c = text[i]
        if quote:
            buf.append(c)
            if c == '\\' and i + 1 < n: buf.append(text[i + 1]); i += 2; continue
            if c == quote: quote = None
            i += 1; continue
        if c in "'\"`": quote = c; buf.append(c); i += 1; continue
        if text.startswith('--', i) and (i + 2 >= n or text[i + 2] in ' \t\r\n') or c == '#':
            j = text.find('\n', i); j = n if j < 0 else j; i = j; continue
        if text.startswith('/*', i):
            j = text.find('*/', i + 2); j = n if j < 0 else j + 2; i = j; continue
        if text.startswith(delim, i):
            st = ''.join(buf).strip()
            if st: out.append(st)
            buf = []; i += len(delim); continue
        buf.append(c); i += 1
    st = ''.join(buf).strip()
    if st: out.append(st)
    return out

def norm_val(v, null_as_zero=False):
    if v is None: return 0.0 if null_as_zero else None
    if isinstance(v, (int, float, decimal.Decimal)): return round(float(v), 1)
    if isinstance(v, (bytes, bytearray)): v = v.decode('utf-8', 'ignore')
    t = str(v).strip()
    try: return round(float(t), 1)
    except ValueError: return t.lower()          # MySQL compares text without case, so do we

# ---------------------------------------------------------------- the server
class Runner:
    def __init__(self, host='127.0.0.1', port=3399, user='root', password=''):
        import pymysql
        self.pymysql = pymysql
        self.con = pymysql.connect(host=host, port=port, user=user, password=password, charset='utf8mb4', autocommit=True)
        self.cur = self.con.cursor()
        self.q("SET SESSION max_statement_time = 10")

    def q(self, sql):
        self.cur.execute(sql)
        return self.cur.fetchall() if self.cur.description else None

    def clean(self):
        for (db,) in self.q("SHOW DATABASES"):
            if db.lower() not in SYSTEM_DBS: self.q(f"DROP DATABASE `{db}`")
        self.q("SET FOREIGN_KEY_CHECKS = 1")

    def run_file(self, text, probes=()):
        """Run statement by statement and keep going after errors (like Workbench, where students run lines one by one).
        Kind to Workbench habits: no database selected -> its last created one (or a scratch one);
        a DROP that would break everything after it (left in the file from a rerun) is skipped. Each is noted."""
        self.clean()
        stmts = split_sql(text)
        outs, errs, skipped, created, fixes = [], 0, 0, [], collections.Counter()
        seen, mine = set(), {}
        def probe(stage):
            for key, (stg, query) in probes:
                if stg == stage and key not in mine:
                    try:
                        self.cur.execute(query); mine[key] = ([d[0] for d in self.cur.description], self.cur.fetchall())
                    except self.pymysql.err.MySQLError: mine[key] = None
        names = lambda st: set(re.findall(r'\w+', st.lower()))
        for i, st in enumerate(stmts):
            for _, (stg, _q) in probes:
                if stg and stg not in seen and re.match(stg, st, re.I): seen.add(stg); probe(stg)
            if SKIP_RE.search(st): skipped += 1; continue
            d = re.match(r'drop\s+(table|database|schema)\s+(if\s+exists\s+)?`?(\w+)', st, re.I)
            if d:
                obj = d.group(3).lower(); later = stmts[i + 1:]
                recreated = any(re.match(rf'create\s+(table|database|schema)\s+(if\s+not\s+exists\s+)?`?{obj}\b', s, re.I) for s in later)
                if not recreated and any(obj in names(s) for s in later): fixes['DROP skipped'] += 1; continue
            m = re.match(r'create\s+(database|schema)\s+(if\s+not\s+exists\s+)?`?(\w+)', st, re.I)
            for attempt in (0, 1):
                try:
                    self.cur.execute(st)
                    if m: created.append(m.group(3))
                    if self.cur.description:
                        outs.append((st, [x[0] for x in self.cur.description], self.cur.fetchall()))
                    break
                except self.pymysql.err.MySQLError as e:
                    code = e.args[0] if e.args else 0
                    if attempt == 0 and code in (1046, 1049):                 # no database selected / USE unknown
                        db = created[-1] if created else '_scratch'
                        if not created: self.q("CREATE DATABASE IF NOT EXISTS _scratch")
                        self.con.select_db(db); fixes['no database selected'] += 1
                        if code == 1049: break                                 # the USE itself: done
                        continue
                    errs += 1; break
        for _, (stg, _q) in probes:
            if stg not in seen: seen.add(stg); probe(stg)
        return {'outputs': outs, 'errors': errs, 'skipped': skipped, 'created': created, 'fixes': fixes, 'mine': mine}

    def find_db(self, table):
        rows = self.q(f"SELECT table_schema FROM information_schema.tables WHERE LOWER(table_name) = '{table.lower()}' "
                      f"AND table_schema NOT IN ('mysql','sys','information_schema','performance_schema')")
        return rows[0][0] if rows else None

# ---------------------------------------------------------------- comparing results
def columns_of(cols, rows, null_as_zero=False):
    return [[norm_val(r[j], null_as_zero) for r in rows] for j in range(len(cols))]

def result_match(exp_cols, exp_rows, got_cols, got_rows, order, null_as_zero=False):
    """'order' (same rows, same order), 'set' (same rows, any order) or None. Extra columns are fine."""
    if len(exp_rows) != len(got_rows): return None
    E = columns_of(exp_cols, exp_rows, null_as_zero); G = columns_of(got_cols, got_rows, null_as_zero)
    if not E: return None
    key = lambda v: (v is None, str(v))
    if all(any(e == g for g in G) for e in E): return 'order'
    if all(any(sorted(e, key=key) == sorted(g, key=key) for g in G) for e in E):
        # same column contents: check whole rows line up when sorted together
        idx = [next(k for k, g in enumerate(G) if sorted(e, key=key) == sorted(g, key=key)) for e in E]
        er = sorted(tuple(map(str, r)) for r in zip(*E)); gr = sorted(tuple(map(str, r)) for r in zip(*[G[k] for k in idx]))
        if er == gr: return 'set'
    return None

def reference(spec, spec_dir, runner):
    """Run the reference solution; expected outputs for output checks (at their stage) and the final state."""
    sol = read_text(spec_dir / spec['solution'])
    stmts = split_sql(sol)
    stages = {}
    for chk in spec['checks']:
        if chk['type'] == 'output': stages.setdefault(chk.get('before') or '', None)
    runner.clean()
    expected = {}
    def snapshot(stage):
        for k, chk in enumerate(spec['checks']):
            if chk['type'] == 'output' and (chk.get('before') or '') == stage:
                runner.q(f"USE `{runner.find_db(spec['main_table'])}`")
                cur = runner.cur; cur.execute(chk['query'])
                expected[k] = ([d[0] for d in cur.description], cur.fetchall())
    done = set()
    for st in stmts:
        for stage in stages:
            if stage and stage not in done and re.match(stage, st, re.I): snapshot(stage); done.add(stage)
        runner.cur.execute(st)
        if runner.cur.description: runner.cur.fetchall()
    for stage in stages:
        if stage not in done: snapshot(stage)
    db = runner.find_db(spec['main_table'])
    state = {}
    for k, chk in enumerate(spec['checks']):
        if chk['type'] in ('state',): state[k] = runner.q(f"USE `{db}`") or runner.q(chk['query'])
        if chk['type'] == 'view':
            runner.q(f"USE `{db}`"); runner.cur.execute(f"SELECT * FROM `{chk['name']}`")
            state[k] = ([d[0].lower() for d in runner.cur.description], runner.cur.fetchall())
    return expected, state

# ---------------------------------------------------------------- scoring one file
def apply_aliases(spec, text):
    """A table created under a near name (player for pro_player): run it as the expected name, note it, small penalty."""
    notes, pen = [], 0
    for want, alts in (spec.get('table_aliases') or {}).items():
        if re.search(rf'create\s+table\s+(if\s+not\s+exists\s+)?`?{want}\b', text, re.I): continue
        for alt in alts:
            if re.search(rf'create\s+table\s+(if\s+not\s+exists\s+)?`?{alt}\b', text, re.I):
                text = re.sub(rf'(?<![\w.]){alt}(?!\w)', want, text, flags=re.I)
                pen += spec.get('alias_penalty', 0); notes.append(f'table {alt} instead of {want} (-{spec.get("alias_penalty", 0)})'); break
    return text, notes, pen

def score_exam(spec, runner, text, expected, state):
    text, alias_notes, alias_pen = apply_aliases(spec, text)
    probes = [(k, (c.get('before') or '', c['query'])) for k, c in enumerate(spec['checks']) if c['type'] == 'output']
    res = runner.run_file(text, probes)
    db = runner.find_db(spec['main_table'])
    got = collections.OrderedDict(); notes = list(alias_notes)
    if alias_pen: got['_alias'] = -alias_pen
    for k, n in res['fixes'].items(): notes.append(f'{k} ({n}x, run anyway)')
    if res['skipped']: notes.append(f"{res['skipped']} statements skipped (users, privileges or files)")
    def add(cid, pts): got[cid] = got.get(cid, 0) + pts
    info = lambda sql: runner.q(sql) or []
    for k, chk in enumerate(spec['checks']):
        t, pts, cid = chk['type'], chk['pts'], chk['id']
        if t == 'images' or t == 'comment': got.setdefault(cid, 0); continue
        if t == 'db':
            add(cid, pts if any(c.lower() == chk['name'].lower() for c in res['created']) else 0); continue
        if t == 'alias':
            add(cid, pts if any(chk['name'].lower() in [c.lower() for c in cols] for _, cols, _ in res['outputs']) else 0); continue
        if t == 'output':
            best = 0
            targets = [expected[k]] + ([res['mine'][k]] if res['mine'].get(k) and res['mine'][k][1] else [])
            for ecols, erows in targets:          # the reference result, or the right query on the student's own data
                for st, cols, rows in res['outputs']:
                    if chk.get('from_view') and chk['from_view'].lower() not in st.lower(): continue
                    m = result_match(ecols, erows, cols, rows, chk.get('order'), chk.get('null_as_zero'))
                    if m == 'order' or (m == 'set' and not chk.get('order')): best = pts; break
                    if m == 'set': best = max(best, chk.get('unordered_pts', 0))
                if best == pts: break
            if not best and chk.get('keyword'):
                if any(chk['keyword'] in re.sub(r'\s+', ' ', st.lower()) for st, _, _ in res['outputs']): best = chk.get('attempt_pts', 0)
            add(cid, best); continue
        if not db: add(cid, 0); continue
        runner.q(f"USE `{db}`")
        if t == 'column':
            r = info(f"SELECT data_type, character_maximum_length, is_nullable, column_key, extra, column_default FROM information_schema.columns "
                     f"WHERE table_schema='{db}' AND LOWER(table_name)='{chk['table'].lower()}' AND LOWER(column_name)='{chk['column'].lower()}'")
            if not r: add(cid, 0); continue
            dt, ln, nul, key, extra, dflt = r[0]; need = chk['need']; ok = 0
            tests = []
            if 'type' in need: tests.append(need['type'] in dt.lower())
            if 'len' in need: tests.append(ln == need['len'])
            if 'null' in need: tests.append((nul == 'YES') == need['null'])
            if 'key' in need: tests.append(key == need['key'] or (need['key'] == 'UNI' and key in ('UNI', 'PRI')))
            if 'auto' in need: tests.append('auto_increment' in (extra or '').lower())
            if 'default' in need: tests.append(str(dflt or '').strip("'") == need['default'])
            add(cid, round(pts * sum(tests) / len(tests), 2)); continue
        if t == 'fk':
            r = info(f"SELECT referenced_table_name, referenced_column_name FROM information_schema.key_column_usage WHERE table_schema='{db}' "
                     f"AND LOWER(table_name)='{chk['table'].lower()}' AND LOWER(column_name)='{chk['column'].lower()}' AND referenced_table_name IS NOT NULL")
            add(cid, pts if r and r[0][0].lower() == chk['ref_table'].lower() and r[0][1].lower() == chk['ref_column'].lower() else 0); continue
        if t == 'state':
            try: mine = runner.q(chk['query'])
            except runner.pymysql.err.MySQLError: mine = None
            norm = lambda rows: [tuple(map(str, (norm_val(v) for v in r))) for r in rows] if rows is not None else []
            a, b = collections.Counter(norm(state[k])), collections.Counter(norm(mine))
            share = sum((a & b).values()) / max(sum(a.values()), sum(b.values()), 1)
            add(cid, round(pts * share, 2)); continue
        if t == 'view':
            try:
                runner.cur.execute(f"SELECT * FROM `{chk['name']}`")
                cols = [d[0].lower() for d in runner.cur.description]; rows = runner.cur.fetchall()
            except runner.pymysql.err.MySQLError:
                add(cid, 0); continue
            ecols, erows = state[k]
            if sorted(cols) == sorted(ecols):
                m = result_match(ecols, erows, cols, rows, False)
                add(cid, pts if m else round(pts * 0.6, 2))
            else:
                add(cid, round(pts * 0.3, 2)); notes.append(f"{chk['name']}: columns differ")
            continue
    if res['errors']: notes.append(f"{res['errors']} statements failed")
    return got, notes, res

def comment_points(chk, text):
    """Points for a written answer in a comment after the problem marker: words that show the idea."""
    low = text.lower(); start = -1
    for a in chk['after']:
        start = low.find(a.lower())
        if start >= 0: break
    if start < 0: return 0, 'no answer comment found'
    tail = low[start:start + 600]
    lines = [l for l in tail.splitlines()[1:6] if l.strip().startswith(('--', '#', '/*', '*')) or '답' in l]
    body = ' '.join(lines) + ' ' + tail.splitlines()[0]
    if not any(w in body for w in chk['words']): return 0, 'answer comment: no permission words (check)'
    if any(w in body for w in chk.get('context', [])): return chk['pts'], ''
    return round(chk['pts'] * 0.6, 2), 'answer comment partly (check)'

# ---------------------------------------------------------------- repos and files
def repos(folder, prefix):
    for _d in (Path(__file__).resolve().parent, Path(__file__).resolve().parents[1]): sys.path.insert(0, str(_d))
    try: from teachers import is_teacher                  # your own accounts are never graded as students
    except ImportError: is_teacher = lambda name: False
    return sorted(p for p in Path(folder).iterdir() if p.is_dir() and p.name.startswith(prefix) and not is_teacher(p.name[len(prefix):]))

def account_ids(folder):
    p = Path(folder) / 'account_fixes.csv'
    if not p.exists(): return {}
    out = {}
    for r in csv.DictReader(open(p, encoding='utf-8-sig')):
        i = re.search(r'\d{6,}', r.get('id') or '')
        if i: out[(r.get('account') or '').strip().lower()] = i.group(0)
    return out

def git_added(repo, rel):
    out = subprocess.run(['git', '-C', str(repo), 'log', '--diff-filter=A', '--format=%ad', '--date=short', '--', rel],
                         capture_output=True, text=True, encoding='utf-8').stdout.split()
    return datetime.date.fromisoformat(out[-1]) if out else None

def files(repo):
    for f in repo.rglob('*'):
        if f.is_file() and '.git' not in f.relative_to(repo).parts: yield f

IMG = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp')

def find_exam_file(repo, spec):
    """The student's exam SQL: by words in the SQL, preferring the named folders; else any SQL in those folders."""
    words = [w.lower() for w in spec['find']['words']]; folders = [f.lower() for f in spec['find']['folders']]
    in_folder = lambda f: any(any(x in part.lower() for x in folders) for part in f.relative_to(repo).parts[:-1])
    cands = []
    for f in files(repo):
        if f.suffix.lower() != '.sql' or f.stat().st_size > 500_000: continue
        t = read_text(f).lower(); hits = sum(w in t for w in words)
        if hits or in_folder(f): cands.append((hits > 0, in_folder(f), hits, f.stat().st_size, f))
    if not cands: return None, 0
    cands.sort(key=lambda x: x[:4], reverse=True)
    return cands[0][4], len(cands)

def exam_images(repo, sql_file, spec):
    folder = sql_file.parent
    imgs = [f for f in folder.rglob('*') if f.suffix.lower() in IMG]
    if not imgs and folder == repo:     # SQL at the top: images beside it or in an exam-named folder
        folders = [x.lower() for x in spec['find']['folders']]
        imgs = [f for f in files(repo) if f.suffix.lower() in IMG and
                (f.parent == repo or any(any(x in p.lower() for x in folders) for p in f.relative_to(repo).parts[:-1]))]
    return len(imgs)

# ---------------------------------------------------------------- commands
def cmd_exam(folder, spec_path, prefix, port):
    spec_path = Path(spec_path); spec = json.load(open(spec_path, encoding='utf-8'))
    runner = Runner(port=port)
    expected, state = reference(spec, spec_path.parent, runner)
    ids = account_ids(folder)
    ids_seen = collections.Counter()
    order = list(dict.fromkeys(c['id'] for c in spec['checks']))
    rows = []; counts = collections.Counter()
    for repo in repos(folder, prefix):
        acc = repo.name[len(prefix):]
        row = {'account': acc, 'id': ids.get(acc.lower(), '')}
        f, n = find_exam_file(repo, spec)
        if not f:
            row.update(score='', notes='no exam SQL file found'); rows.append(row); counts['no file'] += 1; continue
        text = read_text(f)
        got, notes, res = score_exam(spec, runner, text, expected, state)
        for chk in spec['checks']:
            if chk['type'] == 'comment':
                p, why = comment_points(chk, text); got[chk['id']] = got.get(chk['id'], 0) + p
                if why: notes.append(why)
            if chk['type'] == 'images':
                k = exam_images(repo, f, spec); row['images'] = k
                if chk['pts']: got[chk['id']] = round(chk['pts'] * min(k, chk['expect']) / chk['expect'], 2)
                if k < chk['expect']: notes.append(f"{k} of {chk['expect']} screenshots")
        rel = f.relative_to(repo).parts
        where = 'top' if len(rel) == 1 else ('in exam folder' if spec.get('folder') and rel[0].lower() == spec['folder'].lower() else 'elsewhere')
        penalty = 0
        if spec.get('folder') and where != 'in exam folder':
            penalty = spec.get('folder_penalty', 0); notes.append(f"not in {spec['folder']}/ (-{penalty})")
        if n > 1: notes.append(f'{n} candidate files: used the best match')
        total = max(0, round(sum(got.values()) - penalty, 2))
        row.update({c: round(got.get(c, 0), 2) for c in order}); row.update(score=total, penalty=penalty or '', notes='; '.join(notes))
        rows.append(row); counts['graded'] += 1
        if row['id']: ids_seen[row['id']] += 1
    out = Path(folder) / f"sql_exam_{spec_path.stem}.csv"
    with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, fieldnames=['account', 'id', 'score'] + order + ['penalty', 'images', 'notes'], extrasaction='ignore')
        w.writeheader(); w.writerows(rows)
    sc = [r['score'] for r in rows if isinstance(r.get('score'), (int, float))]
    print(f"{spec['name']}: {counts['graded']} graded, {counts['no file']} without a file, {sum(1 for r in rows if not r['id'])} rows without a student number")
    if sc: print(f"  scores out of {spec['max']}: mean {statistics.mean(sc):.1f}, median {statistics.median(sc):.1f}, min {min(sc)}, max {max(sc)}")
    for c in order:
        v = [r.get(c) for r in rows if isinstance(r.get(c), (int, float))]
        cap = sum(x['pts'] for x in spec['checks'] if x['id'] == c)
        if v: print(f"  {c:>6}: mean {statistics.mean(v):.1f} of {cap}, full marks {sum(1 for x in v if x >= cap - 1e-9)}/{len(v)}")
    print(f"  -> {out.name}")
    return rows

def cmd_homework(folder, prefix, start, min_lines=10, grace_days=28, exclude=None, erd_images=2):
    exclude = [x.lower() for x in (exclude or ['midterm', 'final', '기말', '중간', 'flask', 'backup', 'test'])]
    start = datetime.date.fromisoformat(start); ids = account_ids(folder)
    per = {}
    for repo in repos(folder, prefix):
        acc = repo.name[len(prefix):]; seen = set(); good = []; short = 0; imgs = 0
        for f in files(repo):
            rel = '/'.join(f.relative_to(repo).parts); low = rel.lower()
            if any(x in low for x in exclude): continue
            if f.suffix.lower() in IMG: imgs += 1; continue
            if f.suffix.lower() != '.sql': continue
            t = read_text(f); h = hashlib.md5(re.sub(r'\s+', '', t).encode()).hexdigest()
            if h in seen: continue
            seen.add(h)
            lines = [l for l in t.splitlines() if l.strip() and not l.strip().startswith(('--', '#'))]
            if len(lines) <= min_lines: short += 1; continue
            m = re.search(r'(?:week|wk)\s*0?(\d{1,2})|(\d{1,2})\s*주차', low)
            week = int(m.group(1) or m.group(2)) if m else None
            added = git_added(repo, rel); late = False
            if week and added:
                due = start + datetime.timedelta(days=7 * week)            # a week after that class
                late = (added - due).days > grace_days
            good.append(late)
        per[acc] = {'good': good, 'short': short, 'imgs': imgs}
    counts = [len(v['good']) for v in per.values() if v['good']]
    full = statistics.mode(counts) if counts else 0
    rows = []
    for acc, v in per.items():
        marks = ['o' if not late else '~' for late in sorted(v['good'])][:full]
        row = {'account': acc, 'id': ids.get(acc.lower(), '')}
        for i in range(full): row[f'SQL{i + 1}'] = marks[i] if i < len(marks) else '\\'     # \\ = not turned in
        row['ERD'] = 'o' if v['imgs'] >= erd_images else ('~' if v['imgs'] else '\\')
        late = sum(v['good']); notes = []
        if late: notes.append(f'{late} files uploaded more than {grace_days} days after the week')
        if v['short']: notes.append(f"{v['short']} near-empty files not counted")
        if len(v['good']) > full: notes.append(f"{len(v['good'])} files (full credit at {full})")
        row.update(files=len(v['good']), late=late, short=v['short'], images=v['imgs'], notes='; '.join(notes))
        rows.append(row)
    out = Path(folder) / 'sql_homework.csv'
    with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, fieldnames=['account', 'id'] + [f'SQL{i + 1}' for i in range(full)] + ['ERD', 'files', 'late', 'short', 'images', 'notes'])
        w.writeheader(); w.writerows(rows)
    dist = collections.Counter(min(len(v['good']), full) for v in per.values())
    print(f"homework: {len(per)} repos; most common count of real SQL files = {full} (= 100%); "
          f"ERD images >= {erd_images}: {sum(1 for v in per.values() if v['imgs'] >= erd_images)}")
    print('  files credited per repo:', ', '.join(f'{k}: {n}' for k, n in sorted(dist.items())))
    print(f"  late uploads: {sum(1 for v in per.values() if any(v['good']))} repos; near-empty files skipped: {sum(v['short'] for v in per.values())}")
    print(f"  -> {out.name}")
    return rows

def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    prefix = opt('--prefix', '')
    if a and a[0] == 'exam':
        rows = cmd_exam(a[1], a[2], prefix, int(opt('--port', 3399)))
        n = len(rows)
    elif a and a[0] == 'homework':
        rows = cmd_homework(a[1], prefix, opt('--start'), int(opt('--min-lines', 10)), int(opt('--grace-days', 28)))
        n = len(rows)
    else:
        print(__doc__); return
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'attendance'))
        from attendance_compare import record_run
        record_run('sql_grade_' + a[0], near=Path(a[1]), repos=n)
    except Exception:
        pass

if __name__ == '__main__':
    main()
