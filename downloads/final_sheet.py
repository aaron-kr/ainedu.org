"""Final sheet: one workbook per class with everything needed for grading, in your own sheet's row order.

    python final_sheet.py SEMESTER_FOLDER                 # every class in SEMESTER_FOLDER/attendance_classes.json
    python final_sheet.py SEMESTER_FOLDER --only ClassA
    python final_sheet.py SEMESTER_FOLDER --only ClassA --keep-edits   # refresh marks inside a FINAL file you edited
    python final_sheet.py SEMESTER_FOLDER --only ClassA --rebuild      # new layout, keeps names, typed scores, notes, Settings
    python final_sheet.py SEMESTER_FOLDER --restyle                    # colours only, nothing else changes

Writes <class folder>/FINAL_attendance_<class>.xlsx (names: keep it private) with, left to right:
    No, ID, name (and any columns you list, such as GitHub), absences
    attendance: every class hour (15 weeks x 3 hours = 45 marks), merged with the school system by the
                "update absences" rule of attendance_compare.py (--mode update):
                blue = change the system, red = update your own sheet, grey = no attendance in the system that day
    homework:   one column per assignment (Wk1, Wk2 ...), the best mark from every checker file you list
                (o / ~ / \\), then bonus work
    project:    (when the class has "project") no columns here: the Proj points column looks each student's
                "Project score" up in a tab of the same workbook, by student number (column A = ID, column G = score).
                Team projects: the Project tab of project_check.py (parts, talk, peer factor). Individual work
                (papers, talks): the tab score_tab.py writes, e.g. "Research". Change the parts in that tab.
    tests:      each test's version, parts, score used and notes, from your sheet or from a CSV by student number
    points:     attendance, homework, bonus, midterm, final, project
    out of 100: each part times its weight, the total, and the curved total (optional curve in Settings:
                points added to everyone, and/or a scaled curve "multiply by, then add" that lifts low totals more)
    grade:      letter from the cutoffs on the curved total (F when absences reach the limit)
The weights, full marks, costs and cutoffs are cells in the Settings tab (one block per topic: Attendance,
Homework, Weights, Project, Curve, Grade cutoffs), so the formulas follow your changes. Dark borders separate
every section of the FINAL tab (attendance, homework, bonus, each test, points, out of 100, grade) down to
the last student.
The screen shows counts only, never names.

Settings per class: the "final" entry in attendance_classes.json (see attendance_classes.example.json).
"""
import csv, json, re, sys, datetime, collections
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attendance_compare as ac          # readers, the update rule and the run-statistics block
from attendance_compare import record_run, s, cell, L

RANK = {'o': 4, '~': 3, '|': 2, '\\': 1, '': 0}     # | = repo accepted (notebook there) but nothing run or typed
HW_MARK = {'o': 'o', 'O': 'o', 'ㅐ': 'o', '~': '~', '|': '|', '↓': '|', '\\': '\\', '₩': '\\', 'x': '\\'}

def norm(t):
    return re.sub(r'[^0-9a-z가-힣]', '', str(t or '').lower())

def chapter(t):
    m = re.search(r'(\d+)', str(t)); return int(m.group(1)) if m else None

def clean_id(v):
    """'2212345.0' (a number saved by a spreadsheet) -> '2212345'."""
    v = s(v); return v[:-2] if re.fullmatch(r'\d+\.0', v) else v

def col_index(letter):
    j = 0
    for ch in letter: j = j * 26 + ord(ch.upper()) - 64
    return j - 1

# ---------------------------------------------------------------- your sheet: roster in your row order
def roster(path, cfg, sys_ids):
    rows = ac.sheet_with_students(ac.read_any(path), cfg.get('sheet'))
    idc = ac.id_column(rows, prefer=set(sys_ids)); hdr = ac.header_row(rows); nc = ac.name_column(rows, hdr, idc)
    out = []
    for i in ac.student_rows(rows, idc):
        st = {'id': s(rows[i][idc]), 'name': s(cell(rows, i, nc)), 'row': i, 'keep': {}}
        for label, col in (cfg.get('keep_cols') or {}).items():
            st['keep'][label] = s(cell(rows, i, col_index(col)))
        out.append(st)
    return out, rows

def tokens_key(t):
    """Name with its words sorted: 'Kim Min Su' and 'MIN SU KIM' give the same key."""
    return ''.join(sorted(norm(w) for w in re.split(r'[\s_.,-]+', str(t or '')) if norm(w)))

def lookups(students, cfg):
    """account -> id and name -> id, from your sheet."""
    acc, names = {}, {}
    for st in students:
        for label, v in st['keep'].items():
            if not v: continue
            if 'git' in label.lower() or 'account' in label.lower():
                acc[v.split('(')[0].strip().lower()] = st['id']
            names[norm(v)] = st['id']; names[tokens_key(v)] = st['id']
        names[norm(st['name'])] = st['id']; names[tokens_key(st['name'])] = st['id']
    names.pop('', None); acc.pop('', None)
    return acc, names

def similar_pairs(left, right, cutoff=0.8):
    """left: {row_index: [keys]}, right: {id: [keys]} -> {row_index: id}, best pairs first, each used once."""
    import difflib
    def score(a, b):
        sm = difflib.SequenceMatcher(None, a, b)
        r = sm.ratio()
        if r >= cutoff: return r
        lcs = sm.find_longest_match(0, len(a), 0, len(b)).size   # 'kimminsu' inside 'minsu2003'
        return 0.5 + lcs / 100 if lcs >= 5 else 0
    cand = []
    for i, ks in left.items():
        for sid, ws in right.items():
            r = max((score(a, b) for a in ks for b in ws if a and b), default=0)
            if r: cand.append((r, i, sid))
    # a row that fits two students equally, or a student that fits two rows equally, is left for you
    best_i = collections.Counter((i, r) for r, i, _ in cand); best_s = collections.Counter((sid, r) for r, _, sid in cand)
    cand = [(r, i, sid) for r, i, sid in cand if best_i[(i, r)] == 1 and best_s[(sid, r)] == 1]
    out, used = {}, set()
    for r, i, sid in sorted(cand, reverse=True):
        if i in out or sid in used: continue
        out[i] = sid; used.add(sid)
    return out

# ---------------------------------------------------------------- homework
def read_homework(folder, cfg, students, class_dir=None):
    acc, names = lookups(students, cfg)
    ids = {st['id'] for st in students}
    # account maps the Classroom collector made (Classroom name / email -> student number)
    if class_dir is not None:
        for mp in list((class_dir / '_classroom').glob('account_map.csv')) + list((class_dir / '_classroom').glob('*_roster_match.csv')):
            for r in csv.DictReader(open(mp, encoding='utf-8-sig')):
                sid = (r.get('id') or '').strip()
                if sid not in ids: continue
                for k in ('classroom_name', 'email'):
                    v = (r.get(k) or '').strip()
                    if not v: continue
                    if k == 'email': v = v.split('@')[0]
                    acc.setdefault(v.lower(), sid); names.setdefault(norm(v), sid); names.setdefault(tokens_key(v), sid)
    main_cols, bonus_cols, marks, unmatched, sources = [], [], collections.defaultdict(dict), 0, []
    fuzzy = set(); accounts = {}                          # student number -> account seen in a homework file
    def place(title, role):
        """Which column an assignment goes to: (list, key)."""
        key = norm(title)
        if 'bonus' in title.lower():
            if key not in [k for k, _ in bonus_cols]: bonus_cols.append((key, title))
            return key
        if role == 'main':
            if key not in [k for k, _ in main_cols]: main_cols.append((key, title))
            return key
        for k, t in main_cols:                          # an extra source: same title, else same chapter number
            if k == key: return k
        ch = chapter(title)
        if ch is not None:
            for k, t in main_cols:
                if chapter(t) == ch: return k
        key = 'extra:' + key                            # nothing to match: counts as bonus work (can only add)
        if key not in [k for k, _ in bonus_cols]: bonus_cols.append((key, title))
        return key
    for src in cfg.get('homework', []):
        p = folder / src['file']
        if not p.exists():
            sources.append((src['file'], 'not found', 0, 0)); continue
        rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
        if not rows: continue
        fixes = p.parent / 'account_fixes.csv'          # filled in by you for ipynb_homework_check.py
        if fixes.exists():
            for fx in csv.DictReader(open(fixes, encoding='utf-8-sig')):
                fid = clean_id(fx.get('id'))
                if fid in ids and (fx.get('account') or '').strip():
                    acc[fx['account'].strip().lower()] = fid; names[norm(fx['account'])] = fid
        skip = set(src.get('skip', [])) | {src.get('id', 'id'), src.get('name', 'name'), src.get('account', 'account'),
                                          'points', 'note', 'total_points', 'roster_name', 'student_name'}
        titles = [c for c in rows[0].keys() if c not in skip and not c.lower().startswith('points')]
        strip = src.get('strip', '')
        keys = {t: place(t[len(strip):] if strip and t.startswith(strip) else t, src.get('role', 'main')) for t in titles}
        got = miss = 0
        found = {}
        for _d in (Path(__file__).resolve().parent, Path(__file__).resolve().parents[1]): sys.path.insert(0, str(_d))
        try: from teachers import is_teacher
        except ImportError: is_teacher = lambda name: False
        rows = [r for r in rows if not is_teacher(r.get(src.get('account', 'account')))]   # your own accounts
        for i, r in enumerate(rows):
            sid = (r.get(src.get('id', 'id')) or '').strip()
            if sid not in ids:
                a = (r.get(src.get('account', 'account')) or '').strip()
                nm = r.get(src.get('name', 'name')) or r.get('student_name') or r.get('roster_name') or ''
                sid = (acc.get(a.lower()) or names.get(norm(nm)) or names.get(tokens_key(nm))
                       or names.get(norm(a)) or names.get(tokens_key(a)) or '')
            if sid in ids: found[i] = sid
        # what is left: pair by similar spelling (account or name), only with students this file has no row for
        worked = lambda r: any((r.get(x) or '').strip() in ('o', 'O', '~') for x in titles)
        have = {sid for i, sid in found.items() if worked(rows[i])}     # an all-missing row does not count
        left_rows = {i for i, r in enumerate(rows) if i not in found and worked(r)}
        left = {i: [norm(r.get(src.get('account', 'account'))), tokens_key(r.get(src.get('name', 'name')) or r.get('student_name'))]
                for i, r in enumerate(rows) if i in left_rows}
        right = {st['id']: [norm(v.split('(')[0]) for v in st['keep'].values()] + [tokens_key(st['name'])] for st in students if st['id'] not in have}
        for i, sid in similar_pairs(left, right).items():
            found[i] = sid; fuzzy.add(sid)
        for i, r in enumerate(rows):
            sid = found.get(i)
            if not sid:
                miss += 1; continue
            got += 1
            a = (r.get(src.get('account', 'account')) or '').strip()
            if a and not re.fullmatch(r'\d{6,}', a): accounts.setdefault(sid, a)
            for t in titles:
                v = HW_MARK.get((r.get(t) or '').strip(), '')
                k = keys[t]
                if RANK[v] > RANK.get(marks[sid].get(k, ''), 0): marks[sid][k] = v
        unmatched += miss
        sources.append((src['file'], src.get('role', 'main'), got, miss))
    return main_cols, bonus_cols, marks, sources, fuzzy, accounts

# ---------------------------------------------------------------- tests
def read_tests(folder, cfg, students, sheet_rows):
    """Each test: {"name", "kind": MID|FIN|PROJ, "parts": {"Ver": col, ...}, "score": part, "max", "scale"} from
    your sheet (columns by letter) or {"file": csv, "id": "학번", "parts": {"Ver": "version", ...}} by header,
    or {"manual": true, "parts": {"Quiz": ""}} for scores you will type in later (blank columns, full marks counted)."""
    tests = []
    for t in cfg.get('tests', []):
        parts = list(t['parts'].keys()); vals = {}
        if t.get('manual'):                                   # scores you will type in later: blank columns
            vals = {st['id']: {k: None for k in parts} for st in students}
        elif t.get('file'):
            p = folder / t['file']
            rows = list(csv.DictReader(open(p, encoding='utf-8-sig'))) if p.exists() else []
            hdr = list(rows[0].keys()) if rows else []
            def find(h):
                if h in hdr: return h
                return next((x for x in hdr if x.lower().startswith(h.lower())), None)
            cols = {k: find(h) for k, h in t['parts'].items()}
            by = {(r.get(t.get('id', '학번')) or '').strip(): r for r in rows}
            for st in students:
                r = by.get(st['id'])
                vals[st['id']] = {k: (num(r.get(c)) if r and c else None) for k, c in cols.items()}
                if rows and not isinstance(vals[st['id']].get(t['score']), (int, float)):
                    vals[st['id']][t['score']] = 0; vals[st['id']]['_none'] = True   # nothing submitted: 0 (red)
        else:
            for st in students:
                vals[st['id']] = {k: (num(cell(sheet_rows, st['row'], col_index(c))) if st['row'] is not None else None)
                                  for k, c in t['parts'].items()}
        scale = t.get('scale', 1)
        for v in vals.values():
            sc = v.get(t['score'])
            if isinstance(sc, (int, float)) and scale != 1: v[t['score']] = round(sc * scale, 2)
        tests.append({'name': t['name'], 'kind': t.get('kind', 'FIN'), 'manual': bool(t.get('manual')), 'parts': parts, 'score': t['score'],
                      'max': t.get('max', 100), 'vals': vals, 'from_file': bool(t.get('file')),
                      'found': sum(1 for v in vals.values() if isinstance(v.get(t['score']), (int, float)) and not v.get('_none'))})
    return tests

def num(v):
    if v is None: return None
    if isinstance(v, (int, float)): return v
    t = str(v).strip()
    try: return float(t) if '.' in t else int(t)
    except ValueError: return t or None

def read_extra(folder, fin):
    """{student id: (points, note)} from the "extra" files: [{"file": "x.csv", "id": "id", "col": "points", "note": "note"}].
    Several files add up. Points go straight onto the total out of 100 (a bonus, or a correction you decided)."""
    out = {}
    for e in fin.get('extra', []):
        p = folder / e['file']
        if not p.exists():
            print(f"  extra points file not found: {e['file']}"); continue
        with open(p, encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                sid = clean_id(row.get(e.get('id', 'id')))
                v = num(row.get(e.get('col', 'points')))
                if not sid or v in (None, 0): continue
                pts, note = out.get(sid, (0, ''))
                n = s(row.get(e.get('note', 'note')))
                out[sid] = (round(pts + v, 2), '; '.join(x for x in (note, n) if x))
    return out

def project_tab(fin):
    """The tab the Proj points come from ('Project' for project_check.py, or the "tab" you name), or None."""
    pr = fin.get('project')
    if not pr: return None
    return pr.get('tab') or 'Project'

# Settings: (block, [(key, label shown, value, tip)]). The key is what formulas use and what --rebuild matches
# (it sits in hidden column D; older files had the key itself as the label, which matches too).
def settings_blocks(n_hours, W, fin):
    return [
        ('Attendance', [('Class hours', 'class hours', n_hours, 'hours held: weeks x hours per week'),
                        ('Late costs', 'late (x) costs', 0.5, 'hours taken off for one late mark'),
                        ('◆ costs', '◆ costs', 0.75, None), ('Absent costs', 'absent (/) costs', 1, None),
                        ('Excused costs', 'excused (e) costs', 0, None),
                        ('Absence limit (share of hours, F at or over)', 'absence limit (share of hours)', 0.25, 'F at or over this share of hours absent')]),
        ('Homework', [('Homework o points', 'o (done) points', 2, None), ('Homework ~ points', '~ (half) points', 1, None),
                      ('Homework | points', '| (accepted, nothing done) points', fin.get('hw_accepted', 0.5),
                       'repo or notebook accepted, but nothing run, typed or pushed')]),
        ('Weights', [('Weight: attendance', 'attendance', W['att'], None), ('Weight: homework', 'homework', W['hw'], None),
                     ('Weight: midterm', 'midterm', W['mid'], None), ('Weight: final', 'final', W['fin'], None),
                     ('Weight: project / other', 'project / other', W['proj'], 'from the Project (or Research) tab'),
                     ('Weights add up to', 'add up to', None, 'should be 100')]),
        ('Project', [('Project full marks', 'full marks', fin.get('proj_max', 100), None)]),
        ('Curve', [('Curve: points added to everyone', 'points added to everyone', 0, 'a blanket curve: +5 lifts everyone by 5'),
                   ('Curve: scaled, multiply the total by', 'scaled: multiply the total by', 1, 'total x this + the next cell; lifts low totals more'),
                   ('Curve: scaled, then add', 'scaled: then add', 0, 'e.g. x 0.8 + 20: 40 -> 52, 60 -> 68, 80 -> 84, 100 stays 100; x 0.5 + 62 = the AC midterm curve'),
                   ('Curve: highest curved total', 'highest curved total', 100, 'nobody goes over this'),
                   ('Curve: lowest curved total', 'lowest curved total (floor)', fin.get('floor', 0),
                    'nobody goes under this, e.g. 70 = no grade below C0 (an F for absences still applies)')]),
        ('Grade cutoffs (lowest total for the grade)', [(g, g, cut, None) for g, cut in GRADES]),
    ]

def settings_keys(ws):
    """{key: row} for a Settings tab, new block layout (key in column D) or the older flat one (key = label)."""
    out = {}
    for i in range(1, ws.max_row + 1):
        k = s(ws.cell(i, 4).value) or s(ws.cell(i, 1).value)
        if k and k not in out: out[k] = i
    return out

CURVE_NOTE = ('상대평가 reminder: A 25-30% · B 40-45% · rest C/D/F  |  or A 50% · B 50%  |  small class: A 70% · B 30%  ·  '
              'F only for no attendance, D only when everything is failing')
ABSOLUTE_NOTE = ('절대평가 (international students): no curve, students get the grade their total earns  ·  '
                 'F only for no attendance, D only when everything is failing')

def curve_note(cfg):
    """"grading": "absolute" (international students, 절대평가: no curve) or "relative" (Korean students, 상대평가)."""
    g = str((cfg.get('final') or {}).get('grading') or cfg.get('grading') or '').lower()
    if g.startswith('abs'): return ABSOLUTE_NOTE
    if g.startswith('rel'): return CURVE_NOTE
    return 'Grading: set "grading": "absolute" (international, 절대평가, no curve) or "relative" (Korean, 상대평가) in the class settings  ·  ' + CURVE_NOTE

# ---------------------------------------------------------------- the workbook
GRADES = [('A+', 95), ('A0', 90), ('B+', 85), ('B0', 80), ('C+', 75), ('C0', 70), ('D+', 65), ('D0', 60), ('F', 0)]
FILLS = {'blue': 'BFDBFE', 'red': 'FECACA', 'grey': 'E5E7EB', 'yellow': 'FDE68A', 'head': 'F3F4F6', 'att': 'FFF7ED',
         'hw': 'ECFDF5', 'bon': 'FEF9C3', 'mid': 'EDE9FE', 'fin': 'EDE9FE', 'proj': 'EDE9FE', 'pts': 'F3F4F6', 'pct': 'E0F2FE', 'grade': 'FCE7F3'}

# ---------------------------------------------------------------- look: conditional formatting
# Backgrounds come from conditional formatting, so they follow the marks when you edit them.
# The "change" markers are therefore not fills but font + a coloured bottom edge.
CF_ATT = {'/': 'F87171', 'x': 'FDE047', 'e': '93C5FD', '◆': 'C4B5FD'}            # absent, late, excused, ◆
BANDS = [(90, None, '4ADE80', '000000'), (80, 90, 'FDE047', '000000'), (70, 80, 'FDBA74', '000000'),
         (60, 70, 'F87171', '000000'), (None, 60, '111111', 'FFFFFF')]          # total out of 100
LETTER = {'A': BANDS[0], 'B': BANDS[1], 'C': BANDS[2], 'D': BANDS[3], 'F': BANDS[4]}
ZEBRA = 'F1F5F9'
MARK = {'blue': ('1D4ED8', True, False), 'red': ('DC2626', True, False), 'grey': ('9CA3AF', False, True)}
LEGEND = ('attendance: red / absent, yellow x late, blue e excused, purple ◆ · blue bold mark with a blue edge = change the system, '
          'red bold mark with a red edge = update your sheet, grey italic = no attendance in the system that day · '
          'homework: o done, ~ half, | accepted but nothing done (yellow), \\ not turned in (pink) · a red test score = 0 (nothing submitted: check) · '
          'total and grade: green 90+, yellow 80s, orange 70s, red 60s, black under 60')
HW_NONE = 'FBCFE8'                                                              # \ not turned in
HW_ACC = 'FEF08A'                                                               # | accepted, nothing done
ZERO = ('DC2626', 'FFFFFF')                                                     # a test score of 0
ABS_BANDS = [('>=12', 'EF4444', {'bold': True, 'color': 'FFFFFF'}),             # absent hours: F line (bright red, bold)
             ('>10', 'F87171', None),                                           # 11: darker red
             ('>5', 'FBCFE8', None)]                                            # 6-10: light pink

def mark_change(c, col):
    """Show a change marker on an attendance cell without using its background."""
    from openpyxl.styles import Font, Border, Side
    rgb, b, it = MARK[col]
    c.font = Font(bold=b, italic=it, color=rgb, underline='single' if col == 'blue' else None)
    if col in ('blue', 'red'):
        old = c.border
        c.border = Border(left=old.left, right=old.right, top=old.top, bottom=Side(style='medium', color=rgb))

def layout(ws):
    """Read a FINAL tab's layout from its header rows: works on a fresh build and on a file you edited."""
    lab = {j: s(ws.cell(4, j).value) for j in range(1, ws.max_column + 1)}
    kind = {j: s(ws.cell(5, j).value) for j in range(1, ws.max_column + 1)}
    att = [j for j in lab if kind[j] == 'A']
    find = lambda name: max((j for j in lab if lab[j] == name), default=None)     # the last one: tests may have a 'Total' part
    first, last = 7, 6
    for r in range(7, ws.max_row + 1):
        if s(ws.cell(r, 2).value): last = r
        else: break
    weeks = [j for j in att if re.fullmatch(r'W\d+', s(ws.cell(2, j).value))]
    return {'att': att, 'hw': [j for j in lab if kind[j] in ('H', 'BON')], 'tests': [j for j in lab if kind[j] in ('MID', 'FIN', 'PROJ')], 'weeks': weeks, 'total': find('Total'),
            'curved': find('Curved'),
            'grade': find('Grade'), 'id': find('ID') or 2, 'first': first, 'last': last, 'ncol': max(lab), 'lab': lab, 'kind': kind}

def style_sheet(ws):
    """Conditional formatting, zebra rows and week borders on a FINAL tab (rerunnable)."""
    from openpyxl.styles import PatternFill, Font, Border, Side
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.formatting.formatting import ConditionalFormattingList
    from openpyxl.utils import get_column_letter as CL
    L_ = layout(ws); r0, r1 = L_['first'], L_['last']
    if r1 < r0: return L_
    fill = lambda rgb: PatternFill(start_color=rgb, end_color=rgb, fill_type='solid')
    ws.conditional_formatting = ConditionalFormattingList()                # ours only: rebuilt every time
    # old static fills in student rows (change markers, "no homework" yellow) -> markers / nothing
    back = {v: k for k, v in FILLS.items() if k in ('blue', 'red', 'grey', 'yellow')}
    for r in range(r0, r1 + 1):
        for j in L_['att'] + L_['hw']:
            c = ws.cell(r, j); rgb = (c.fill.fgColor.rgb or '')[-6:] if c.fill and c.fill.fill_type == 'solid' else ''
            if rgb in back:
                c.fill = PatternFill(fill_type=None)
                if j in L_['att'] and back[rgb] in MARK: mark_change(c, back[rgb])
    # attendance marks
    if L_['att']:
        a, b = CL(L_['att'][0]), CL(L_['att'][-1]); rng = f'{a}{r0}:{b}{r1}'
        for mark, rgb in CF_ATT.items():
            ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{a}{r0}="{mark}"'], fill=fill(rgb), stopIfTrue=True))
    # absence count (hours): over 5 pink, over 10 darker red, 12+ bold bright red (the F line at 25% of 45 hours)
    for j in [j for j, lab in L_['lab'].items() if lab == 'Abs']:
        a = f'{CL(j)}{r0}'
        for cond, bg, font in ABS_BANDS:
            ws.conditional_formatting.add(f'{a}:{CL(j)}{r1}', FormulaRule(
                formula=[f'AND(ISNUMBER({a}),{a}{cond})'], fill=fill(bg), font=font and Font(**font), stopIfTrue=True))
    # homework not turned in, and test scores of 0
    for j in L_['hw']:
        a = f'{CL(j)}{r0}'
        ws.conditional_formatting.add(f'{a}:{CL(j)}{r1}', FormulaRule(formula=[f'{a}="\\"'], fill=fill(HW_NONE), stopIfTrue=True))
        ws.conditional_formatting.add(f'{a}:{CL(j)}{r1}', FormulaRule(formula=[f'{a}="|"'], fill=fill(HW_ACC), stopIfTrue=True))
    for j in L_['tests']:
        a = f'{CL(j)}{r0}'
        ws.conditional_formatting.add(f'{a}:{CL(j)}{r1}', FormulaRule(formula=[f'AND(ISNUMBER({a}),{a}=0)'], fill=fill(ZERO[0]),
                                                                      font=Font(color=ZERO[1], bold=True), stopIfTrue=True))
    # total and grade bands
    for tc in (L_['total'], L_['curved']):
        if not tc: continue
        t = f'{CL(tc)}{r0}'
        for lo, hi, bg, fg in BANDS:
            cond = [f'ISNUMBER({t})'] + ([f'{t}>={lo}'] if lo is not None else []) + ([f'{t}<{hi}'] if hi is not None else [])
            ws.conditional_formatting.add(f'{t}:{CL(tc)}{r1}', FormulaRule(
                formula=[f'AND({",".join(cond)})'], fill=fill(bg), font=Font(color=fg, bold=True), stopIfTrue=True))
    if L_['grade']:
        g = f'{CL(L_["grade"])}{r0}'
        for letter, (lo, hi, bg, fg) in LETTER.items():
            ws.conditional_formatting.add(f'{g}:{CL(L_["grade"])}{r1}', FormulaRule(
                formula=[f'LEFT({g},1)="{letter}"'], fill=fill(bg), font=Font(color=fg, bold=True), stopIfTrue=True))
    # zebra last = lowest priority, so the marks above win
    ws.conditional_formatting.add(f'A{r0}:{CL(L_["ncol"])}{r1}', FormulaRule(formula=['MOD(ROW(),2)=0'], fill=fill(ZEBRA)))
    # darker border around each week's hours
    med = Side(style='medium', color='374151')
    edges = set(L_['weeks']); right = L_['att'][-1] if L_['att'] else None
    for j in L_['att']:
        for r in range(2, r1 + 1):
            c = ws.cell(r, j); o = c.border
            c.border = Border(left=med if j in edges else (o.left if o.left and o.left.style != 'medium' else None),
                              right=med if j == right else None, top=o.top, bottom=o.bottom)
    if L_['att'] and right + 1 <= L_['ncol']:
        for r in range(2, r1 + 1):
            c = ws.cell(r, right + 1); o = c.border
            c.border = Border(left=med, right=o.right, top=o.top, bottom=o.bottom)
    # dark section borders: every coloured group in row 2 (attendance, homework, bonus, each test, points,
    # out of 100, grade) gets a thick left edge from row 2 down to the last student; the last column a right edge
    thick = Side(style='thick', color='111827')
    starts = {L_['att'][0]} if L_['att'] else set()
    starts |= {j for j in range(1, L_['ncol'] + 1) if s(ws.cell(2, j).value) and not re.fullmatch(r'W\d+', s(ws.cell(2, j).value))}
    for j in sorted(starts):
        for r in range(2, r1 + 1):
            c = ws.cell(r, j); o = c.border
            c.border = Border(left=thick, right=o.right, top=o.top, bottom=o.bottom)
    for r in range(2, r1 + 1):
        c = ws.cell(r, L_['ncol']); o = c.border
        c.border = Border(left=o.left, right=thick, top=o.top, bottom=o.bottom)
    # legend in A1 (only when it is still our own text)
    a1 = s(ws['A1'].value)
    if a1.startswith('FINAL ·'):
        ws['A1'] = ' · '.join(a1.split(' · ')[:3]) + ' · ' + LEGEND
    return L_

def final_path(cfg, folder):
    return folder / cfg.get("folder", ".") / f"FINAL_attendance_{cfg['name']}.xlsx"

def fix_accounts(students, class_dir, fin):
    """account_fixes.csv rows with a student number also correct the GitHub column shown in the FINAL tab."""
    p = class_dir / 'account_fixes.csv'
    git = [k for k in (fin.get('keep_cols') or {}) if 'git' in k.lower()]
    if not p.exists() or not git: return 0
    by_id = {clean_id(r.get('id')): s(r.get('account')) for r in csv.DictReader(open(p, encoding='utf-8-sig'))
             if clean_id(r.get('id')) and s(r.get('kind', 'github')).lower() in ('github', 'account', '')}
    n = 0
    for st in students:
        acc = by_id.get(st['id'])
        if acc and norm(acc) not in norm(st['keep'].get(git[0])):
            st['keep'][git[0]] = acc; st.setdefault('fixed', True); n += 1
    return n

def build(cls, folder, out_path=None):
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as CL
    cfg = dict(cls); cfg.setdefault('year', 2026)
    fin = cfg.get('final', {})
    att = ac.update_absences(cfg, folder)                     # version 2 merge, one mark per hour
    students, sheet_rows = roster(folder / cfg['mine'], dict(cfg, **fin), att['rows'].keys())
    fix_accounts(students, folder / cfg.get('folder', '.'), fin)
    known = {st['id'] for st in students}
    for sid, (nm, _) in att['rows'].items():                  # in the system only: add at the end
        if sid not in known: students.append({'id': sid, 'name': nm, 'row': None, 'keep': {}, 'system_only': True})
    main_cols, bonus_cols, hw, sources, fuzzy, accounts = read_homework(folder, fin, students, folder / cfg.get('folder', '.'))
    keep = list((fin.get('keep_cols') or {}).keys())
    if accounts and not any('git' in k.lower() or 'account' in k.lower() for k in keep):
        keep.append('GitHub')                                  # names and accounts side by side, to check in one sheet
        for st in students: st['keep'].setdefault('GitHub', accounts.get(st['id']))
    tests = read_tests(folder, fin, students, sheet_rows)
    xtra = read_extra(folder, fin)
    n_hours = len(att['dates']) * att['hours']
    W = dict({'att': 20, 'hw': 20, 'mid': 30, 'fin': 30, 'proj': 0}, **fin.get('weights', {}))

    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'FINAL'
    se = wb.create_sheet('Settings'); ch = wb.create_sheet('Changes'); nt = wb.create_sheet('Notes')
    F = lambda k: PatternFill('solid', fgColor=FILLS[k])
    bold = Font(bold=True); small = Font(size=8, color='666666')
    thin = Side(style='thin', color='999999')

    # ---- Settings ----
    se['A1'] = 'Settings: change the yellow cells, the FINAL tab follows'; se['A1'].font = Font(bold=True, size=12)
    se.cell(1, 3, curve_note(cfg)).font = Font(size=9, color='9D174D')
    SET = {}; i = 3; wrows = []
    for block, rows_ in settings_blocks(n_hours, W, fin):
        se.cell(i, 1, block).font = Font(bold=True, size=11); i += 1
        if block.startswith('Grade cutoffs'): g0 = i
        for key, label, v, tip in rows_:
            se.cell(i, 1, label); se.cell(i, 4, key).font = Font(color='FFFFFF', size=7)
            if v is not None and key != 'Weights add up to':
                se.cell(i, 5, v).font = Font(color='FFFFFF', size=7)   # what the config said at this build (rebuild: last change wins)
            if key == 'Weights add up to':
                se.cell(i, 2, f'=SUM(B{wrows[0]}:B{wrows[-1]})').font = bold
            else:
                se.cell(i, 2, v).fill = F('bon')
                if key.startswith('Weight:'): wrows.append(i)
            if tip: se.cell(i, 3, tip).font = Font(size=9, color='666666')
            SET[key] = f'Settings!$B${i}'; i += 1
        i += 1                                                     # one empty row between blocks
    CUTS = (f'Settings!$B${g0}:$B${g0 + len(GRADES) - 1}', f'Settings!$A${g0}:$A${g0 + len(GRADES) - 1}')
    se.column_dimensions['A'].width = 34; se.column_dimensions['B'].width = 10; se.column_dimensions['C'].width = 70
    se.column_dimensions['D'].hidden = True; se.column_dimensions['E'].hidden = True

    # ---- column plan ----
    cols = [('No', 'id', None), ('ID', 'id', None), ('Name', 'id', None)] + [(k, 'id', None) for k in keep] + [('Abs', 'abs', None)]
    c_att0 = len(cols) + 1
    for d in att['dates']:
        for h in range(att['hours']): cols.append((f'{h + 1}', 'A', d))
    c_hw0 = len(cols) + 1
    for i, (k, t) in enumerate(main_cols, 1): cols.append((f'Wk{i}', 'H', t))
    c_bon0 = len(cols) + 1
    for i, (k, t) in enumerate(bonus_cols, 1): cols.append((f'B{i}', 'BON', t))
    ptab = project_tab(fin)
    c_proj0 = len(cols) + 1
    c_test = {}
    for t in tests:
        c_test[t['name']] = len(cols) + 1
        for p in t['parts']: cols.append((p, t['kind'] if p == t['score'] else 'N', t['name']))
    POINTS = ['Abs', 'Late', 'Att', 'HW', 'Bonus', 'Mid', 'Fin', 'Proj', 'Points']
    PCT = ['Att %', 'HW %', 'Mid %', 'Fin %', 'Proj %', 'Extra', 'Total', 'Curved']
    c_pts = len(cols) + 1
    for p in POINTS: cols.append((p, 'P', None))
    c_pct = len(cols) + 1
    for p in PCT: cols.append((p, '%', None))
    c_gr = len(cols) + 1
    cols += [('Grade', 'G', None), ('Note', 'N', None)]
    C = {name: c_pts + i for i, name in enumerate(POINTS)}; C.update({name: c_pct + i for i, name in enumerate(PCT)})
    C['Grade'] = c_gr; C['Note'] = c_gr + 1

    # ---- header rows 1-6, students from row 7 ----
    R0 = 7
    ws['A1'] = f"FINAL · {cfg['name']} · built {datetime.date.today().isoformat()} · {LEGEND}"
    ws['A1'].font = Font(bold=True)
    for j, (lab, kind, extra) in enumerate(cols, 1):
        ws.cell(4, j, lab); ws.cell(5, j, kind if kind in ('A', 'H', 'BON', 'MID', 'FIN', 'PROJ', 'N') else '')
        if kind == 'A' and lab == '1':
            ws.cell(3, j, extra); ws.cell(2, j, f'W{att["dates"].index(extra) + 1}')
        if kind in ('H', 'BON'): ws.cell(3, j, extra)
    ws.cell(2, c_hw0, 'Homework') if main_cols else None
    ws.cell(2, c_bon0, 'Bonus work') if bonus_cols else None
    for t in tests: ws.cell(2, c_test[t['name']], t['name'])
    ws.cell(1, c_pct, curve_note(cfg)).font = Font(size=9, color='9D174D')
    ws.cell(2, c_pts, 'Points'); ws.cell(2, c_pct, 'Out of 100'); ws.cell(2, c_gr, 'Grade')
    ws.cell(5, 1, 'kind'); ws.cell(6, 1, 'max')
    att_rng = lambda r: f'{CL(c_att0)}{r}:{CL(c_hw0 - 1)}{r}'
    hw_rng = lambda r: f'{CL(c_hw0)}{r}:{CL(max(c_hw0, c_bon0 - 1))}{r}'
    bon_end = c_proj0 - 1
    bon_rng = lambda r: f'{CL(c_bon0)}{r}:{CL(max(c_bon0, bon_end))}{r}'
    score_cells = lambda r, kind: [f'{CL(c_test[t["name"]] + t["parts"].index(t["score"]))}{r}' for t in tests if t['kind'] == kind]
    # maxes (row 6)
    ws.cell(6, C['Att'], f'={SET["Class hours"]}')
    ws.cell(6, C['HW'], f'={len(main_cols)}*{SET["Homework o points"]}')
    for kind, key in (('MID', 'Mid'), ('FIN', 'Fin')):
        ws.cell(6, C[key], sum(t['max'] for t in tests if t['kind'] == kind) or None)
    ws.cell(6, C['Proj'], f'={SET["Project full marks"]}')
    for key, w in (('Att %', 'Weight: attendance'), ('HW %', 'Weight: homework'), ('Mid %', 'Weight: midterm'),
                   ('Fin %', 'Weight: final'), ('Proj %', 'Weight: project / other')):
        ws.cell(6, C[key], f'={SET[w]}')
    ws.cell(6, C['Total'], f'=SUM({CL(C["Att %"])}6:{CL(C["Proj %"])}6)')
    for t in tests:
        ws.cell(6, c_test[t['name']] + t['parts'].index(t['score']), t['max'])

    changes = []
    for n, st in enumerate(students, 1):
        r = R0 + n - 1; sid = st['id']
        ws.cell(r, 1, n); ws.cell(r, 2, sid); ws.cell(r, 3, st['name'])
        for k, lab in enumerate(keep): ws.cell(r, 4 + k, st['keep'].get(lab))
        out = att['rows'].get(sid, (st['name'], []))[1]
        for k, (f, col, m, sv) in enumerate(out):
            c = ws.cell(r, c_att0 + k, ac.PERIOD_SHOW[f]); c.alignment = Alignment(horizontal='center')
            if col: mark_change(c, col)
        for i, (k, t) in enumerate(main_cols):
            v = hw.get(sid, {}).get(k, '') or '\\'                  # no file found = not turned in
            ws.cell(r, c_hw0 + i, v).alignment = Alignment(horizontal='center')
        for i, (k, t) in enumerate(bonus_cols):
            v = hw.get(sid, {}).get(k, '')
            ws.cell(r, c_bon0 + i, v or None).alignment = Alignment(horizontal='center')
        for t in tests:
            for p_i, p in enumerate(t['parts']):
                ws.cell(r, c_test[t['name']] + p_i, t['vals'].get(sid, {}).get(p))
        if ptab:
            # the student's "Project score" (column G) in the Project / Research tab, by student number (column A);
            # whole-column lookup, so that tab can grow; blank until the tab exists
            look = f"INDEX('{ptab}'!$G:$G,MATCH($B{r},'{ptab}'!$A:$A,0))"
            ws.cell(r, C['Proj'], f'=IFERROR(IF(ISNUMBER({look}),{look},""),"")')
        A = att_rng(r)
        cnt = lambda rng, mark: f'SUMPRODUCT(--({rng}="{mark}"))'
        ws.cell(r, C['Abs'], '=' + cnt(A, '/'))
        ws.cell(r, c_att0 - 1, f'={CL(C["Abs"])}{r}')
        ws.cell(r, C['Late'], '=' + cnt(A, 'x'))
        ws.cell(r, C['Att'], f'=MAX(0,{SET["Class hours"]}-{cnt(A, "/")}*{SET["Absent costs"]}-{cnt(A, "x")}*{SET["Late costs"]}'
                             f'-{cnt(A, "◆")}*{SET["◆ costs"]}-{cnt(A, "e")}*{SET["Excused costs"]})')
        if main_cols:
            ws.cell(r, C['HW'], f'={cnt(hw_rng(r), "o")}*{SET["Homework o points"]}+{cnt(hw_rng(r), "~")}*{SET["Homework ~ points"]}'
                                f'+{cnt(hw_rng(r), "|")}*{SET["Homework | points"]}')
        if bonus_cols:
            ws.cell(r, C['Bonus'], f'={cnt(bon_rng(r), "o")}*{SET["Homework o points"]}+{cnt(bon_rng(r), "~")}*{SET["Homework ~ points"]}')
        for kind, key in (('MID', 'Mid'), ('FIN', 'Fin')):
            cells = score_cells(r, kind)
            if cells: ws.cell(r, C[key], f'=IF(COUNT({",".join(cells)})=0,"",SUM({",".join(cells)}))')
        ws.cell(r, C['Points'], f'=SUM({CL(C["Att"])}{r}:{CL(C["Proj"])}{r})')
        P = lambda k: f'{CL(C[k])}{r}'; M = lambda k: f'{CL(C[k])}$6'
        ws.cell(r, C['Att %'], f'=IF({M("Att")}>0,{P("Att")}/{M("Att")}*{CL(C["Att %"])}$6,0)')
        ws.cell(r, C['HW %'], f'=IF(N({M("HW")})>0,MIN(1,(N({P("HW")})+N({P("Bonus")}))/{M("HW")})*{CL(C["HW %"])}$6,0)')
        ws.cell(r, C['Mid %'], f'=IF(N({M("Mid")})>0,N({P("Mid")})/{M("Mid")}*{CL(C["Mid %"])}$6,0)')
        ws.cell(r, C['Fin %'], f'=IF(N({M("Fin")})>0,N({P("Fin")})/{M("Fin")}*{CL(C["Fin %"])}$6,0)')
        ws.cell(r, C['Proj %'], f'=IF(N({M("Proj")})>0,N({P("Proj")})/{M("Proj")}*{CL(C["Proj %"])}$6,0)')
        if sid in xtra: ws.cell(r, C['Extra'], xtra[sid][0])
        ws.cell(r, C['Total'], f'=ROUND(SUM({CL(C["Att %"])}{r}:{CL(C["Proj %"])}{r})+N({P("Extra")}),2)')
        ws.cell(r, C['Curved'], f'=ROUND(MAX({SET["Curve: lowest curved total"]},MIN({SET["Curve: highest curved total"]},MAX({P("Total")},{P("Total")}*{SET["Curve: scaled, multiply the total by"]}'
                                f'+{SET["Curve: scaled, then add"]})+{SET["Curve: points added to everyone"]})),2)')
        ws.cell(r, C['Grade'], f'=IF({P("Abs")}>={SET["Class hours"]}*{SET["Absence limit (share of hours, F at or over)"]},"F",'
                               f'INDEX({CUTS[1]},MIN({len(GRADES)},COUNTIF({CUTS[0]},">"&{P("Curved")})+1)))')
        notes = []
        if st.get('system_only'): notes.append('only in the system')
        if main_cols and not hw.get(sid): notes.append('no homework record: check the account')
        held = [f for f, *_ in out if f != 'N']
        if held and sum(f == 'A' for f in held) >= 0.8 * len(held): notes.append('absent from almost every class (dropped?)')
        none = [t['name'] for t in tests if t['vals'].get(sid, {}).get('_none')]
        if none: notes.append('nothing submitted (0): ' + ', '.join(none))
        if sid in fuzzy: notes.append('homework matched by a similar account or name: check')
        missing = [t['name'] for t in tests if not t.get('manual') and not t['vals'].get(sid, {}).get('_none') and not isinstance(t['vals'].get(sid, {}).get(t['score']), (int, float))]
        if missing: notes.append('no score: ' + ', '.join(missing))
        if sid in xtra and xtra[sid][1]: notes.append('extra: ' + xtra[sid][1])
        ws.cell(r, C['Note'], '; '.join(notes) or None)
        for k, (f, col, m, sv) in enumerate(out):
            if col in ('blue', 'red'):
                d = att['dates'][k // att['hours']]
                changes.append((col, d, k % att['hours'] + 1, sid, st['name'], ac.NAME.get(m, m), ac.NAME.get(sv, sv), ac.PERIOD_SHOW[f]))
        for key in ('Att', 'Att %', 'HW %', 'Mid %', 'Fin %', 'Proj %', 'Extra', 'Total', 'Curved', 'Mid', 'Fin', 'Proj'):
            ws.cell(r, C[key]).number_format = '0.0#'
    last = R0 + len(students) - 1
    g = f'{CL(C["Grade"])}{R0}:{CL(C["Grade"])}{last}'
    share = lambda pat: f'TEXT(COUNTIF({g},"{pat}")/MAX(1,COUNTA({g})),"0%")'
    ws.cell(1, C['Note'], f'="now: A "&{share("A*")}&" · B "&{share("B*")}&" · C "&{share("C*")}&" · D "&{share("D*")}&" · F "&{share("F")}')
    ws.cell(1, C['Note']).font = Font(size=9, bold=True, color='9D174D')

    # ---- styling ----
    groups = [(c_att0, c_hw0 - 1, 'att'), (c_hw0, c_bon0 - 1, 'hw'), (c_bon0, c_proj0 - 1, 'bon'),
              (c_pts, c_pct - 1, 'pts'), (c_pct, c_gr - 1, 'pct'), (c_gr, c_gr + 1, 'grade')]
    for t in tests:
        a = c_test[t['name']]; groups.append((a, a + len(t['parts']) - 1, 'mid' if t['kind'] == 'MID' else 'fin'))
    for a, b, k in groups:
        for j in range(a, b + 1):
            for rr in range(2, 7):
                ws.cell(rr, j).fill = F(k); ws.cell(rr, j).font = Font(bold=rr in (2, 4), size=9)
            ws.cell(2, j).border = Border(left=thin) if j == a else Border()
            for rr in range(R0, last + 1):
                c = ws.cell(rr, j)
                if j == a: c.border = Border(left=thin)
    for j in range(1, len(cols) + 1):
        lab, kind, _ = cols[j - 1]
        ws.column_dimensions[CL(j)].width = 3.2 if kind in ('A', 'H', 'BON') else (14 if j in (2, 3) else (30 if lab == 'Note' else 7))
    for k in range(len(keep)): ws.column_dimensions[CL(4 + k)].width = 14
    for j in range(c_hw0, c_proj0):
        ws.cell(3, j).alignment = Alignment(text_rotation=90, vertical='bottom'); ws.cell(3, j).font = Font(size=7)
    ws.row_dimensions[3].height = 90
    for j in range(c_att0, c_hw0):
        ws.cell(3, j).alignment = Alignment(text_rotation=90); ws.cell(3, j).font = Font(size=7)
    ws.freeze_panes = ws.cell(R0, c_att0)
    for rr in range(R0, last + 1):
        ws.cell(rr, C['Note']).alignment = Alignment(horizontal='left')

    # ---- Changes ----
    ch.append(['Do this', 'Date', 'Hour', 'ID', 'Name', 'Your sheet', 'System', 'Final mark', 'Done?'])
    for c in ch[1]: c.font = bold
    for col, d, h, sid, nm, m, sv, f in sorted(changes, key=lambda x: (x[0], x[1], x[3], x[2])):
        ch.append(['change the system' if col == 'blue' else 'update your sheet', d, h, sid, nm, m, sv, f, ''])
        ch.cell(ch.max_row, 1).fill = F(col)
    ch.auto_filter.ref = ch.dimensions; ch.freeze_panes = 'A2'
    for c, w in zip('ABCDEFGHI', (20, 8, 6, 12, 14, 16, 16, 9, 7)): ch.column_dimensions[c].width = w

    # ---- Notes ----
    nt['A1'] = 'Where everything came from'; nt['A1'].font = Font(bold=True, size=12)
    nt.append(['Attendance', f"your sheet {cfg['mine']} + system {cfg['system']} (rule: any non-absent mark wins; truth side: {cfg.get('truth', 'mine')})"])
    nt.append(['', 'days the system took no attendance: ' + (', '.join(d for d in att['dates'] if not att['taken'][d]) or 'none')])
    nt.append(['Homework files', 'role', 'students matched', 'rows not matched'])
    for f_, role, got, miss in sources: nt.append([f_, role, got, miss])
    nt.append(['Homework columns', '; '.join(f'Wk{i}: {t}' for i, (_, t) in enumerate(main_cols, 1))])
    nt.append(['Bonus columns', '; '.join(f'B{i}: {t}' for i, (_, t) in enumerate(bonus_cols, 1))])
    if ptab: nt.append(['Project', f"Proj points = the student's Project score in the {ptab} tab (column G, matched by student number in "
                        f"column A). Change parts, talk and peer factor there; the FINAL tab follows."])
    nt.append(['Extra', 'points added to one student\'s total (Out of 100): from ' + (', '.join(e['file'] for e in fin.get('extra', [])) or 'no file') +
               ', or type a number in the Extra column (kept on --rebuild). Total = weighted parts + Extra.'])
    nt.append(['Curve', 'Curved = max(floor, min(highest, max(Total, Total x multiply + add) + points for everyone)); the grade uses Curved. '
               'All curve cells in Settings start at "no change".'])
    for t in tests: nt.append([f"Test {t['name']}", f"score used: {t['score']} (full marks {t['max']}), found for {t['found']} of {len(students)}"])
    nt.append([]); nt.append(['Formulas', 'Att = hours - / x absent cost - x x late cost - ◆ x ◆ cost - e x excused cost;  HW = o x 2 + ~ x 1;  '
                              'HW % = min(1, (HW + bonus) / HW full marks) x weight;  Grade = F when absences >= limit, else the cutoffs'])
    nt.column_dimensions['A'].width = 40; nt.column_dimensions['B'].width = 120

    style_sheet(ws)
    out_path = out_path or final_path(cfg, folder)
    wb.save(out_path)
    k = collections.Counter(x[0] for x in changes)
    return {'name': cfg['name'], 'path': out_path, 'students': len(students), 'hours': n_hours, 'blue': k['blue'], 'red': k['red'],
            'hw': len(main_cols), 'bonus': len(bonus_cols), 'tests': [(t['name'], t['found']) for t in tests],
            'no_hw': sum(1 for st in students if main_cols and not hw.get(st['id'])), 'sources': sources, 'fuzzy': len(fuzzy)}

def backup(path):
    """Copy a file you may have edited before changing it in place: ~/ainedu-private/out/backups/<name>.<time>.xlsx"""
    import shutil
    d = Path.home() / 'ainedu-private' / 'out' / 'backups'; d.mkdir(parents=True, exist_ok=True)
    dst = d / f"{path.stem}.{datetime.datetime.now():%Y%m%d-%H%M%S}{path.suffix}"
    shutil.copy2(path, dst); return dst

def col_keys(ws):
    """Column -> key that survives your edits: ('A', date, hour), ('H', title), ('G', label) for the GitHub column."""
    L_ = layout(ws); keys = {}; day = None
    for j in L_['att']:
        day = s(ws.cell(3, j).value) or day; keys[j] = ('A', day[:10], L_['lab'][j])
    for j in L_['hw']: keys[j] = (L_['kind'][j], s(ws.cell(3, j).value))
    for j, lab in L_['lab'].items():
        if 'git' in lab.lower() or 'account' in lab.lower(): keys[j] = ('K', lab)
    return keys, L_

def keep_edits(cls, folder):
    """Build a fresh sheet aside, then copy only attendance, homework and GitHub cells into your file by student
    number, so your typed scores, weights and formulas stay. Columns that are new in the fresh build are listed."""
    import openpyxl, copy, tempfile
    cfg = dict(cls); path = final_path(cfg, folder)
    tmp = Path(tempfile.mkdtemp()) / path.name
    r = build(cls, folder, out_path=tmp)
    if not path.exists():
        path.write_bytes(tmp.read_bytes()); return dict(r, copied=0, new_cols=[], backup=None)
    bk = backup(path)
    wb = openpyxl.load_workbook(path); ws = wb['FINAL']
    fw = openpyxl.load_workbook(tmp)['FINAL']
    k_old, L_old = col_keys(ws); k_new, L_new = col_keys(fw)
    where_old = {v: j for j, v in k_old.items()}
    rows_old = {s(ws.cell(rr, L_old['id']).value): rr for rr in range(L_old['first'], L_old['last'] + 1)}
    copied = 0; missing_rows = 0
    for rr in range(L_new['first'], L_new['last'] + 1):
        ro = rows_old.get(s(fw.cell(rr, L_new['id']).value))
        if not ro: missing_rows += 1; continue
        for j, key in k_new.items():
            jo = where_old.get(key)
            if not jo: continue
            src, dst = fw.cell(rr, j), ws.cell(ro, jo)
            if s(src.value) != s(dst.value): copied += 1
            dst.value = src.value
            if key[0] == 'A': dst.font = copy.copy(src.font); dst.border = copy.copy(src.border)
    new_cols = sorted({' '.join(map(str, k)) for k in k_new.values() if k not in where_old})
    style_sheet(ws)
    wb.save(path)
    return dict(r, path=path, copied=copied, new_cols=new_cols, missing_rows=missing_rows, backup=bk)

TYPED = ('Name', 'No')                                  # columns you fill in by hand

def is_formula(v):
    """A formula, also one Excel saved as an array formula (openpyxl gives an ArrayFormula object, not text)."""
    return (isinstance(v, str) and v.startswith('=')) or hasattr(v, 'text') and str(getattr(v, 'text', '')).startswith('=')

def rebuild(cls, folder):
    """A fresh layout (new columns, new marks) that keeps what you typed in your FINAL file: names, scores of tests
    you type yourself (manual or from your sheet), extra note text and the Settings values. Attendance, homework
    and CSV test scores come fresh from their sources. Your old file is backed up first."""
    import openpyxl, tempfile
    cfg = dict(cls); path = final_path(cfg, folder)
    if not path.exists(): return dict(build(cls, folder), kept=0, backup=None, lost=[])
    bk = backup(path)
    old = openpyxl.load_workbook(path)
    tmp = Path(tempfile.mkdtemp()) / path.name
    r = build(cls, folder, out_path=tmp)
    new = openpyxl.load_workbook(tmp)
    fin = cfg.get('final', {})
    typed_tests = {t['name'] for t in fin.get('tests', []) if t.get('manual') or not t.get('file')}
    def keys(ws):
        out, grp = {}, ''
        for j in range(1, ws.max_column + 1):
            k = s(ws.cell(5, j).value); grp = s(ws.cell(2, j).value) or (grp if k in ('MID', 'FIN', 'PROJ', 'N') else '')
            out[j] = (grp, s(ws.cell(4, j).value))
        return out
    wo, wn = old['FINAL'], new['FINAL']
    ko, kn = keys(wo), keys(wn); where = {v: j for j, v in ko.items()}
    Lo, Ln = layout(wo), layout(wn)
    rows_o = {clean_id(wo.cell(rr, Lo['id']).value): rr for rr in range(Lo['first'], Lo['last'] + 1)}
    kept = 0
    for rr in range(Ln['first'], Ln['last'] + 1):
        ro = rows_o.get(clean_id(wn.cell(rr, Ln['id']).value))
        if not ro: continue
        for j, (grp, lab) in kn.items():
            jo = where.get((grp, lab))
            if not jo: continue
            ov = wo.cell(ro, jo).value; nv = wn.cell(rr, j).value
            if ov in (None, '') or is_formula(ov): continue
            typed_over = is_formula(nv) or (nv in (None, '') and s(wn.cell(5, j).value) != 'A')   # typed over a formula, or into a cell we leave blank
            if lab == 'Note': typed_over = False                  # the note is merged below: stale automatic notes must not come back
            if lab in TYPED or grp in typed_tests or typed_over or (lab in fin.get('keep_cols', {}) and nv in (None, '')):
                if s(ov) != s(nv): wn.cell(rr, j).value = ov; kept += 1
            elif lab == 'Note':                                   # your own words in the note stay
                mine = [x for x in s(ov).split('; ') if x and x not in s(nv).split('; ') and not re.match(
                    r'(no homework record|homework matched|no score|only in the system|absent from|nothing submitted)', x)]
                if mine: wn.cell(rr, j).value = '; '.join([x for x in [s(nv)] + mine if x]); kept += 1
    for j, key in kn.items():                                    # row 6 (full marks, weights) typed over formulas
        jo = where.get(key)
        if not jo: continue
        ov, nv = wo.cell(6, jo).value, wn.cell(6, j).value
        if ov not in (None, '') and not is_formula(ov) and s(ov) != s(nv): wn.cell(6, j).value = ov; kept += 1
    so, sn = old['Settings'], new['Settings']                     # your weights, costs and cutoffs (old or new layout)
    ko_s, kn_s = settings_keys(so), settings_keys(sn)
    settings_note = []
    for k, i in kn_s.items():
        io = ko_s.get(k)
        if not io: continue
        ov = so.cell(io, 2).value; cfg_now = sn.cell(i, 2).value; cfg_then = so.cell(io, 5).value
        if ov is None or is_formula(ov) or s(ov) == s(cfg_now): continue
        # last change wins: the config changed since the last build -> the config; otherwise your Settings edit
        if cfg_then is not None and s(cfg_then) != s(cfg_now):
            settings_note.append(f'{k}: config {cfg_then} -> {cfg_now} (used; Settings had {ov})')
        else:
            sn.cell(i, 2).value = ov; kept += 1
            if cfg_then is None: settings_note.append(f'{k}: kept Settings {ov} (config says {cfg_now}; older file, no record of the last config)')
    lost = sorted({f'{g} {l}'.strip() for (g, l) in ko.values()} - {f'{g} {l}'.strip() for (g, l) in kn.values()})
    extra = [n for n in old.sheetnames if n not in new.sheetnames]   # your own tabs (and Project) come along as values
    for n in extra:
        src, dst = old[n], new.create_sheet(n)
        for row in src.iter_rows():
            for c in row:
                if c.value is not None: dst.cell(c.row, c.column, c.value.text if hasattr(c.value, 'text') else c.value)
    new.save(path)
    return dict(r, path=path, kept=kept, backup=bk, lost=lost, tabs=extra, settings=settings_note)

def restyle(cls, folder):
    import openpyxl
    path = final_path(dict(cls), folder)
    bk = backup(path); wb = openpyxl.load_workbook(path); L_ = style_sheet(wb['FINAL']); wb.save(path)
    return {'name': cls['name'], 'path': path, 'rows': L_['last'] - L_['first'] + 1, 'backup': bk}

def main():
    folder = Path(sys.argv[1]).expanduser()
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    conf = json.load(open(folder / 'attendance_classes.json', encoding='utf-8'))
    done = []
    for cls in conf['classes']:
        if only and cls['name'] != only: continue
        cls.setdefault('year', conf.get('year', 2026))
        hand_kept = (cls.get('final') or {}).get('official')     # "final": {"official": "why"}: your own layout
        if hand_kept and '--keep-edits' not in sys.argv:
            print(f"== {cls['name']}: skipped. The FINAL file is your own layout ({hand_kept}). "
                  f"Use --keep-edits, or remove 'official' from the config to build over it."); continue
        if '--restyle' in sys.argv:
            r = restyle(cls, folder)
            print(f"== {r['name']}: restyled {r['rows']} rows in place (backup in {r['backup'].parent})"); continue
        if '--rebuild' in sys.argv:
            r = rebuild(cls, folder); done.append(r)
            print(f"== {r['name']}: rebuilt with {r['students']} students, {r['hw']} homework columns; kept {r['kept']} cells you typed"
                  + (f"; backup in {r['backup'].parent}" if r.get('backup') else ''))
            if r['lost']: print(f"     columns in your file that the new layout lacks: {len(r['lost'])} (their values are in the backup)")
            for line in r.get('settings', []): print(f"     Settings: {line}")
            continue
        if '--keep-edits' in sys.argv:
            r = keep_edits(cls, folder); done.append(r)
            print(f"== {r['name']}: kept your edits, refreshed {r['copied']} attendance / homework / GitHub cells"
                  + (f", {r['missing_rows']} students not in your file" if r.get('missing_rows') else '')
                  + (f"; backup in {r['backup'].parent}" if r.get('backup') else ''))
            if r['new_cols']: print(f"     columns in a fresh build that your file lacks: {len(r['new_cols'])} (rebuild to add them)")
            continue
        r = build(cls, folder); done.append(r)
        print(f"== {r['name']}: {r['students']} students, {r['hours']} hours (blue {r['blue']}, red {r['red']}), "
              f"{r['hw']} homework + {r['bonus']} bonus columns, no homework record {r['no_hw']}, similar-name matches {r['fuzzy']}, "
              f"tests {', '.join(f'{n} {c}' for n, c in r['tests']) or 'none'}")
        for f_, role, got, miss in r['sources']: print(f'     {role:8} {got:3} matched, {miss:3} not matched  ({Path(f_).name})')
        print(f"     -> {r['path'].relative_to(folder)}")
    if not done: return
    rec = record_run('final_sheet', near=folder, classes=len(done), students=sum(r['students'] for r in done),
                     hours=sum(r['students'] * r['hours'] for r in done), homework_columns=sum(r['hw'] for r in done),
                     blue=sum(r['blue'] for r in done), red=sum(r['red'] for r in done))
    if rec: print(f'Run statistics added to {rec}')

if __name__ == '__main__':
    main()
