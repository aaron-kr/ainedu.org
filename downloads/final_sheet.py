"""Final sheet: one workbook per class with everything needed for grading, in your own sheet's row order.

    python final_sheet.py SEMESTER_FOLDER                 # every class in SEMESTER_FOLDER/attendance_classes.json
    python final_sheet.py SEMESTER_FOLDER --only ClassA

Writes <class folder>/FINAL_attendance_<class>.xlsx (names: keep it private) with, left to right:
    No, ID, name (and any columns you list, such as GitHub), absences
    attendance: every class hour (15 weeks x 3 hours = 45 marks), merged with the school system by the
                "update absences" rule of attendance_compare.py (--mode update):
                blue = change the system, red = update your own sheet, grey = no attendance in the system that day
    homework:   one column per assignment (Wk1, Wk2 ...), the best mark from every checker file you list
                (o / ~ / \\), then bonus work
    tests:      each test's version, parts, score used and notes, from your sheet or from a CSV by student number
    points:     attendance, homework, bonus, midterm, final, project
    out of 100: each part times its weight, the total
    grade:      letter from the cutoffs (F when absences reach the limit)
The weights, full marks, costs and cutoffs are cells in the Settings tab, so the formulas follow your changes.
The screen shows counts only, never names.

Settings per class: the "final" entry in attendance_classes.json (see attendance_classes.example.json).
"""
import csv, json, re, sys, datetime, collections
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attendance_compare as ac          # readers, the update rule and the run-statistics block
from attendance_compare import record_run, s, cell, L

RANK = {'o': 3, '~': 2, '\\': 1, '': 0}
HW_MARK = {'o': 'o', 'O': 'o', 'ㅐ': 'o', '~': '~', '\\': '\\', '₩': '\\', 'x': '\\'}

def norm(t):
    return re.sub(r'[^0-9a-z가-힣]', '', str(t or '').lower())

def chapter(t):
    m = re.search(r'(\d+)', str(t)); return int(m.group(1)) if m else None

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
    fuzzy = set()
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
                if (fx.get('id') or '').strip() in ids and (fx.get('account') or '').strip():
                    acc[fx['account'].strip().lower()] = fx['id'].strip(); names[norm(fx['account'])] = fx['id'].strip()
        skip = set(src.get('skip', [])) | {src.get('id', 'id'), src.get('name', 'name'), src.get('account', 'account'),
                                          'points', 'note', 'total_points', 'roster_name', 'student_name'}
        titles = [c for c in rows[0].keys() if c not in skip and not c.lower().startswith('points')]
        strip = src.get('strip', '')
        keys = {t: place(t[len(strip):] if strip and t.startswith(strip) else t, src.get('role', 'main')) for t in titles}
        got = miss = 0
        found = {}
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
            for t in titles:
                v = HW_MARK.get((r.get(t) or '').strip(), '')
                k = keys[t]
                if RANK[v] > RANK.get(marks[sid].get(k, ''), 0): marks[sid][k] = v
        unmatched += miss
        sources.append((src['file'], src.get('role', 'main'), got, miss))
    return main_cols, bonus_cols, marks, sources, fuzzy

# ---------------------------------------------------------------- tests
def read_tests(folder, cfg, students, sheet_rows):
    """Each test: {"name", "kind": MID|FIN|PROJ, "parts": {"Ver": col, ...}, "score": part, "max", "scale"} from
    your sheet (columns by letter) or {"file": csv, "id": "학번", "parts": {"Ver": "version", ...}} by header."""
    tests = []
    for t in cfg.get('tests', []):
        parts = list(t['parts'].keys()); vals = {}
        if t.get('file'):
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
        else:
            for st in students:
                vals[st['id']] = {k: (num(cell(sheet_rows, st['row'], col_index(c))) if st['row'] is not None else None)
                                  for k, c in t['parts'].items()}
        scale = t.get('scale', 1)
        for v in vals.values():
            sc = v.get(t['score'])
            if isinstance(sc, (int, float)) and scale != 1: v[t['score']] = round(sc * scale, 2)
        tests.append({'name': t['name'], 'kind': t.get('kind', 'FIN'), 'parts': parts, 'score': t['score'],
                      'max': t.get('max', 100), 'vals': vals, 'found': sum(1 for v in vals.values() if isinstance(v.get(t['score']), (int, float)))})
    return tests

def num(v):
    if v is None: return None
    if isinstance(v, (int, float)): return v
    t = str(v).strip()
    try: return float(t) if '.' in t else int(t)
    except ValueError: return t or None

# ---------------------------------------------------------------- the workbook
GRADES = [('A+', 95), ('A0', 90), ('B+', 85), ('B0', 80), ('C+', 75), ('C0', 70), ('D+', 65), ('D0', 60), ('F', 0)]
FILLS = {'blue': 'BFDBFE', 'red': 'FECACA', 'grey': 'E5E7EB', 'yellow': 'FDE68A', 'head': 'F3F4F6', 'att': 'FFF7ED',
         'hw': 'ECFDF5', 'bon': 'FEF9C3', 'mid': 'EDE9FE', 'fin': 'EDE9FE', 'proj': 'EDE9FE', 'pts': 'F3F4F6', 'pct': 'E0F2FE', 'grade': 'FCE7F3'}

def build(cls, folder):
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as CL
    cfg = dict(cls); cfg.setdefault('year', 2026)
    fin = cfg.get('final', {})
    att = ac.update_absences(cfg, folder)                     # version 2 merge, one mark per hour
    students, sheet_rows = roster(folder / cfg['mine'], dict(cfg, **fin), att['rows'].keys())
    known = {st['id'] for st in students}
    for sid, (nm, _) in att['rows'].items():                  # in the system only: add at the end
        if sid not in known: students.append({'id': sid, 'name': nm, 'row': None, 'keep': {}, 'system_only': True})
    main_cols, bonus_cols, hw, sources, fuzzy = read_homework(folder, fin, students, folder / cfg.get('folder', '.'))
    tests = read_tests(folder, fin, students, sheet_rows)
    n_hours = len(att['dates']) * att['hours']
    W = dict({'att': 20, 'hw': 20, 'mid': 30, 'fin': 30, 'proj': 0}, **fin.get('weights', {}))

    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'FINAL'
    se = wb.create_sheet('Settings'); ch = wb.create_sheet('Changes'); nt = wb.create_sheet('Notes')
    F = lambda k: PatternFill('solid', fgColor=FILLS[k])
    bold = Font(bold=True); small = Font(size=8, color='666666')
    thin = Side(style='thin', color='999999')

    # ---- Settings ----
    se['A1'] = 'Settings: change these, the FINAL tab follows'; se['A1'].font = Font(bold=True, size=12)
    srows = [('Class hours', n_hours), ('Late costs', 0.5), ('◆ costs', 0.75), ('Absent costs', 1), ('Excused costs', 0),
             ('Homework o points', 2), ('Homework ~ points', 1), ('Absence limit (share of hours, F at or over)', 0.25),
             ('Weight: attendance', W['att']), ('Weight: homework', W['hw']), ('Weight: midterm', W['mid']),
             ('Weight: final', W['fin']), ('Weight: project / other', W['proj']), ('Project full marks', fin.get('proj_max', 100))]
    SET = {}
    for i, (k, v) in enumerate(srows, 3):
        se.cell(i, 1, k); se.cell(i, 2, v).fill = F('bon'); SET[k] = f'Settings!$B${i}'
    se.cell(3 + len(srows), 1, 'Weights add up to'); se.cell(3 + len(srows), 2, f'=SUM(B11:B15)')
    g0 = 5 + len(srows)
    se.cell(g0 - 1, 1, 'Grade cutoffs (lowest total for the grade)').font = bold
    for i, (g, cut) in enumerate(GRADES):
        se.cell(g0 + i, 1, g); se.cell(g0 + i, 2, cut).fill = F('bon')
    CUTS = (f'Settings!$B${g0}:$B${g0 + len(GRADES) - 1}', f'Settings!$A${g0}:$A${g0 + len(GRADES) - 1}')
    se.column_dimensions['A'].width = 44

    # ---- column plan ----
    keep = list((fin.get('keep_cols') or {}).keys())
    cols = [('No', 'id', None), ('ID', 'id', None), ('Name', 'id', None)] + [(k, 'id', None) for k in keep] + [('Abs', 'abs', None)]
    c_att0 = len(cols) + 1
    for d in att['dates']:
        for h in range(att['hours']): cols.append((f'{h + 1}', 'A', d))
    c_hw0 = len(cols) + 1
    for i, (k, t) in enumerate(main_cols, 1): cols.append((f'Wk{i}', 'H', t))
    c_bon0 = len(cols) + 1
    for i, (k, t) in enumerate(bonus_cols, 1): cols.append((f'B{i}', 'BON', t))
    c_test = {}
    for t in tests:
        c_test[t['name']] = len(cols) + 1
        for p in t['parts']: cols.append((p, t['kind'] if p == t['score'] else 'N', t['name']))
    POINTS = ['Abs', 'Late', 'Att', 'HW', 'Bonus', 'Mid', 'Fin', 'Proj', 'Points']
    PCT = ['Att %', 'HW %', 'Mid %', 'Fin %', 'Proj %', 'Total']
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
    ws['A1'] = (f"FINAL · {cfg['name']} · built {datetime.date.today().isoformat()} · attendance: blue = change the system, "
                f"red = update your sheet, grey = no attendance in the system that day · homework: yellow = no record found")
    ws['A1'].font = Font(bold=True)
    for j, (lab, kind, extra) in enumerate(cols, 1):
        ws.cell(4, j, lab); ws.cell(5, j, kind if kind in ('A', 'H', 'BON', 'MID', 'FIN', 'PROJ', 'N') else '')
        if kind == 'A' and lab == '1':
            ws.cell(3, j, extra); ws.cell(2, j, f'W{att["dates"].index(extra) + 1}')
        if kind in ('H', 'BON'): ws.cell(3, j, extra)
    ws.cell(2, c_hw0, 'Homework') if main_cols else None
    ws.cell(2, c_bon0, 'Bonus work') if bonus_cols else None
    for t in tests: ws.cell(2, c_test[t['name']], t['name'])
    ws.cell(2, c_pts, 'Points'); ws.cell(2, c_pct, 'Out of 100'); ws.cell(2, c_gr, 'Grade')
    ws.cell(5, 1, 'kind'); ws.cell(6, 1, 'max')
    att_rng = lambda r: f'{CL(c_att0)}{r}:{CL(c_hw0 - 1)}{r}'
    hw_rng = lambda r: f'{CL(c_hw0)}{r}:{CL(max(c_hw0, c_bon0 - 1))}{r}'
    bon_rng = lambda r: f'{CL(c_bon0)}{r}:{CL(max(c_bon0, (min(c_test.values()) if c_test else c_pts) - 1))}{r}'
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
            if col: c.fill = F(col)
        for i, (k, t) in enumerate(main_cols):
            v = hw.get(sid, {}).get(k, '')
            c = ws.cell(r, c_hw0 + i, v or None); c.alignment = Alignment(horizontal='center')
            if not hw.get(sid): c.fill = F('yellow')
        for i, (k, t) in enumerate(bonus_cols):
            v = hw.get(sid, {}).get(k, '')
            ws.cell(r, c_bon0 + i, v or None).alignment = Alignment(horizontal='center')
        for t in tests:
            for p_i, p in enumerate(t['parts']):
                ws.cell(r, c_test[t['name']] + p_i, t['vals'].get(sid, {}).get(p))
        A = att_rng(r)
        cnt = lambda rng, mark: f'SUMPRODUCT(--({rng}="{mark}"))'
        ws.cell(r, C['Abs'], '=' + cnt(A, '/'))
        ws.cell(r, c_att0 - 1, f'={CL(C["Abs"])}{r}')
        ws.cell(r, C['Late'], '=' + cnt(A, 'x'))
        ws.cell(r, C['Att'], f'=MAX(0,{SET["Class hours"]}-{cnt(A, "/")}*{SET["Absent costs"]}-{cnt(A, "x")}*{SET["Late costs"]}'
                             f'-{cnt(A, "◆")}*{SET["◆ costs"]}-{cnt(A, "e")}*{SET["Excused costs"]})')
        if main_cols:
            ws.cell(r, C['HW'], f'={cnt(hw_rng(r), "o")}*{SET["Homework o points"]}+{cnt(hw_rng(r), "~")}*{SET["Homework ~ points"]}')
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
        ws.cell(r, C['Total'], f'=ROUND(SUM({CL(C["Att %"])}{r}:{CL(C["Proj %"])}{r}),2)')
        ws.cell(r, C['Grade'], f'=IF({P("Abs")}>={SET["Class hours"]}*{SET["Absence limit (share of hours, F at or over)"]},"F",'
                               f'INDEX({CUTS[1]},MIN({len(GRADES)},COUNTIF({CUTS[0]},">"&{P("Total")})+1)))')
        notes = []
        if st.get('system_only'): notes.append('only in the system')
        if main_cols and not hw.get(sid): notes.append('no homework record: check the account')
        if sid in fuzzy: notes.append('homework matched by a similar account or name: check')
        missing = [t['name'] for t in tests if not isinstance(t['vals'].get(sid, {}).get(t['score']), (int, float))]
        if missing: notes.append('no score: ' + ', '.join(missing))
        ws.cell(r, C['Note'], '; '.join(notes) or None)
        for k, (f, col, m, sv) in enumerate(out):
            if col in ('blue', 'red'):
                d = att['dates'][k // att['hours']]
                changes.append((col, d, k % att['hours'] + 1, sid, st['name'], ac.NAME.get(m, m), ac.NAME.get(sv, sv), ac.PERIOD_SHOW[f]))
        for key in ('Att', 'Att %', 'HW %', 'Mid %', 'Fin %', 'Proj %', 'Total', 'Mid', 'Fin'):
            ws.cell(r, C[key]).number_format = '0.0#'
    last = R0 + len(students) - 1

    # ---- styling ----
    groups = [(c_att0, c_hw0 - 1, 'att'), (c_hw0, c_bon0 - 1, 'hw'), (c_bon0, (min(c_test.values()) if c_test else c_pts) - 1, 'bon'),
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
    for j in range(c_hw0, c_test and min(c_test.values()) or c_pts):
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
    for t in tests: nt.append([f"Test {t['name']}", f"score used: {t['score']} (full marks {t['max']}), found for {t['found']} of {len(students)}"])
    nt.append([]); nt.append(['Formulas', 'Att = hours - / x absent cost - x x late cost - ◆ x ◆ cost - e x excused cost;  HW = o x 2 + ~ x 1;  '
                              'HW % = min(1, (HW + bonus) / HW full marks) x weight;  Grade = F when absences >= limit, else the cutoffs'])
    nt.column_dimensions['A'].width = 40; nt.column_dimensions['B'].width = 120

    out_path = folder / cfg.get("folder", ".") / f"FINAL_attendance_{cfg['name']}.xlsx"
    wb.save(out_path)
    k = collections.Counter(x[0] for x in changes)
    return {'name': cfg['name'], 'path': out_path, 'students': len(students), 'hours': n_hours, 'blue': k['blue'], 'red': k['red'],
            'hw': len(main_cols), 'bonus': len(bonus_cols), 'tests': [(t['name'], t['found']) for t in tests],
            'no_hw': sum(1 for st in students if main_cols and not hw.get(st['id'])), 'sources': sources, 'fuzzy': len(fuzzy)}

def main():
    folder = Path(sys.argv[1]).expanduser()
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    conf = json.load(open(folder / 'attendance_classes.json', encoding='utf-8'))
    done = []
    for cls in conf['classes']:
        if only and cls['name'] != only: continue
        cls.setdefault('year', conf.get('year', 2026))
        r = build(cls, folder); done.append(r)
        print(f"== {r['name']}: {r['students']} students, {r['hours']} hours (blue {r['blue']}, red {r['red']}), "
              f"{r['hw']} homework + {r['bonus']} bonus columns, no homework record {r['no_hw']}, similar-name matches {r['fuzzy']}, "
              f"tests {', '.join(f'{n} {c}' for n, c in r['tests']) or 'none'}")
        for f_, role, got, miss in r['sources']: print(f'     {role:8} {got:3} matched, {miss:3} not matched  ({Path(f_).name})')
        print(f"     -> {r['path'].relative_to(folder)}")
    rec = record_run('final_sheet', near=folder, classes=len(done), students=sum(r['students'] for r in done),
                     hours=sum(r['students'] * r['hours'] for r in done), homework_columns=sum(r['hw'] for r in done),
                     blue=sum(r['blue'] for r in done), red=sum(r['red'] for r in done))
    if rec: print(f'Run statistics added to {rec}')

if __name__ == '__main__':
    main()
