"""Grade check: is each class's grade distribution sensible, and which scores deserve a second look?

    python grade_check.py SEMESTER_FOLDER                  # every FINAL_attendance_*.xlsx under the folder
    python grade_check.py FINAL_attendance_ClassA.xlsx ... # some files
    python grade_check.py scores.csv --total Total --tests Mid,Fin --abs Abs --hours 45 [--hw HW --att Att]   # any table (0-100)
    add --out FOLDER to put the report somewhere else

For each class: count, mean, median, standard deviation, skew, a text histogram, the letter grades, how many
students sit at the top of each test (a "ceiling"), and whether the scores split into two groups (bimodal).

Then, per student, signs that are worth a look (never proof of cheating):
    high test, low attendance   a test score in the top part of the class while missing many classes
    test above coursework       a test far above the same student's homework and attendance (z-scores)
    jump between tests          a test far above or below the same student's other test
    lone top score              one score far above everyone else in a class with a low average
Every flag is a reason to look again at the paper, the seat plan or the proctor notes, nothing more.

FINAL workbooks hold formulas: the tool first recalculates a COPY in Excel (Windows) or LibreOffice, never your file.
The screen shows counts only. The full report with student numbers (no names) goes to
~/ainedu-private/out/grade_check/grade_check_<date>.md and .csv  (keep them private).
"""
import csv, sys, re, math, json, shutil, statistics, subprocess, tempfile, datetime, collections
from pathlib import Path

GRADE_ORDER = ['A+', 'A0', 'A', 'B+', 'B0', 'B', 'C+', 'C0', 'C', 'D+', 'D0', 'D', 'F', 'P', 'NP']
OUT = Path.home() / 'ainedu-private' / 'out' / 'grade_check'

# ---------------------------------------------------------------- reading
def s(v):
    return '' if v is None else str(v).strip()

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

def recalc_copy(path):
    """Copy the workbook to a temp folder and let Excel (or LibreOffice) compute every formula there."""
    tmp = Path(tempfile.mkdtemp()) / path.name
    shutil.copy2(path, tmp)
    ps = ("$x=New-Object -ComObject Excel.Application;$x.Visible=$false;$x.DisplayAlerts=$false;"
          f"$w=$x.Workbooks.Open('{tmp}');$x.CalculateFull();$w.Save();$w.Close($false);$x.Quit()")
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, timeout=180)
        if r.returncode == 0: return tmp, 'Excel'
    except (OSError, subprocess.TimeoutExpired):
        pass
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if soffice:
        out = tmp.parent / 'lo'; out.mkdir()
        subprocess.run([soffice, '--headless', '--convert-to', 'xlsx', '--outdir', str(out), str(tmp)], capture_output=True, timeout=300)
        if (out / tmp.name).exists(): return out / tmp.name, 'LibreOffice'
    return tmp, None

def read_final(path):
    """A FINAL_attendance workbook (final_sheet.py layout): one record per student."""
    import openpyxl
    calc, engine = recalc_copy(path)
    ws = openpyxl.load_workbook(calc, data_only=True)['FINAL']
    lab = {j: s(ws.cell(4, j).value) for j in range(1, ws.max_column + 1)}
    kind = {j: s(ws.cell(5, j).value) for j in range(1, ws.max_column + 1)}
    last = lambda name: max((j for j in lab if lab[j] == name), default=None)
    grp, group = '', {}
    for j in lab:
        grp = s(ws.cell(2, j).value) or grp; group[j] = grp
    tests = {f"{group[j]}" if lab[j] in ('Score', 'Code', 'Q', 'Quiz', 'Total') else f"{group[j]} {lab[j]}": j
             for j in lab if kind[j] in ('MID', 'FIN', 'PROJ')}
    maxes = {k: num(ws.cell(6, j).value) or 100 for k, j in tests.items()}
    hours = sum(1 for j in lab if kind[j] == 'A')
    c = {k: last(k) for k in ('Abs', 'Att %', 'HW %', 'Total', 'Grade')}
    w = {k: num(ws.cell(6, c[k]).value) if c[k] else None for k in ('Att %', 'HW %')}
    rows = []
    for r in range(7, ws.max_row + 1):
        sid = s(ws.cell(r, 2).value)
        if not sid: break
        g = lambda k: ws.cell(r, c[k]).value if c[k] else None
        rec = {'id': sid, 'total': num(g('Total')), 'grade': s(g('Grade')), 'abs': num(g('Abs')),
               'att': (num(g('Att %')) or 0) / w['Att %'] * 100 if w['Att %'] else None,
               'hw': (num(g('HW %')) or 0) / w['HW %'] * 100 if w['HW %'] else None, 'tests': {}}
        for k, j in tests.items():
            v = num(ws.cell(r, j).value)
            if v is not None: rec['tests'][k] = v / maxes[k] * 100
        rows.append(rec)
    if all(x['total'] is None for x in rows):
        engine = None
    return rows, hours, engine

def read_table(path, total, tests, absc, hours, idc='id', hwc=None, attc=None):
    rows = []
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        rows.append({'id': s(r.get(idc)), 'total': num(r.get(total)), 'grade': s(r.get('Grade') or r.get('grade')),
                     'abs': num(r.get(absc)) if absc else None, 'att': num(r.get(attc)) if attc else None,
                     'hw': num(r.get(hwc)) if hwc else None,
                     'tests': {t: num(r.get(t)) for t in tests if num(r.get(t)) is not None}})
    return rows, hours, 'csv'

# ---------------------------------------------------------------- statistics
def describe(xs):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2: return {'n': n}
    m = statistics.fmean(xs); sd = statistics.stdev(xs)
    d = {'n': n, 'mean': m, 'median': statistics.median(xs), 'sd': sd, 'min': min(xs), 'max': max(xs)}
    if sd > 0 and n >= 4:
        z = [(x - m) / sd for x in xs]
        d['skew'] = n / ((n - 1) * (n - 2)) * sum(v ** 3 for v in z) if n > 2 else 0
        k = n * (n + 1) / ((n - 1) * (n - 2) * (n - 3)) * sum(v ** 4 for v in z) - 3 * (n - 1) ** 2 / ((n - 2) * (n - 3))
        d['kurt'] = k
        d['bimodal'] = (d['skew'] ** 2 + 1) / (k + 3 * (n - 1) ** 2 / ((n - 2) * (n - 3)))   # Sarle: > 0.555 hints two groups
    return d

def hist(xs, width=10, bar=30):
    xs = [x for x in xs if x is not None]
    bins = collections.Counter(min(int(x // width), 100 // width - 1) for x in xs)
    top = max(bins.values()) if bins else 1
    return [f"{b * width:>3}-{b * width + width - 1:<3} {'#' * round(bins[b] / top * bar):<{bar}} {bins[b]}"
            for b in range(100 // width)]

def zscores(vals):
    xs = [v for v in vals.values() if v is not None]
    if len(xs) < 5: return {}
    m, sd = statistics.fmean(xs), statistics.pstdev(xs)
    return {k: (v - m) / sd for k, v in vals.items() if v is not None and sd > 0}

def check_class(name, rows, hours):
    flags = []
    tnames = sorted({t for r in rows for t in r['tests']})
    z_t = {t: zscores({r['id']: r['tests'].get(t) for r in rows}) for t in tnames}
    work = {r['id']: statistics.fmean([v for v in (r['att'], r['hw']) if v is not None]) for r in rows
            if r['att'] is not None or r['hw'] is not None}
    z_w = zscores(work)
    stats_t = {t: describe([r['tests'].get(t) for r in rows]) for t in tnames}
    for r in rows:
        sid = r['id']
        absr = (r['abs'] or 0) / hours if hours and r['abs'] is not None else None
        for t in tnames:
            v = r['tests'].get(t); zt = z_t[t].get(sid)
            if v is None or zt is None: continue
            if absr is not None and absr >= 0.15 and zt >= 1.0 and v >= 80:
                flags.append((sid, 'high test, low attendance', f'{t} {v:.0f}% with {absr:.0%} of hours absent'))
            if sid in z_w and zt - z_w[sid] >= 2.0 and v >= 70:
                flags.append((sid, 'test above coursework', f'{t} z {zt:+.1f} vs homework + attendance z {z_w[sid]:+.1f}'))
            st = stats_t[t]
            if st.get('sd') and v >= st['mean'] + 2.5 * st['sd'] and st['mean'] < 60:
                flags.append((sid, 'lone top score', f"{t} {v:.0f}% where the class mean is {st['mean']:.0f}%"))
        for a in tnames:
            for b in tnames:
                if a >= b: continue
                za, zb = z_t[a].get(sid), z_t[b].get(sid)
                if za is None or zb is None: continue
                if abs(za - zb) >= 2.0:
                    hi, lo = (a, b) if za > zb else (b, a)
                    flags.append((sid, 'jump between tests', f'{hi} z {max(za, zb):+.1f} vs {lo} z {min(za, zb):+.1f}'))
    totals = describe([r['total'] for r in rows])
    grades = collections.Counter(r['grade'] for r in rows if r['grade'])
    n = sum(grades.values()) or 1
    share = lambda ls: sum(v for k, v in grades.items() if k[:1] in ls) / n
    notes = []
    if totals.get('bimodal', 0) > 0.555 and abs(totals.get('skew', 0)) < 1 and totals['n'] >= 10: notes.append('totals look like two groups (bimodal): check who is in the low group (absence, no submissions?)')
    if totals.get('skew', 0) < -1: notes.append('totals pile up at the top (strong negative skew)')
    if totals.get('skew', 0) > 1: notes.append('totals pile up at the bottom (strong positive skew)')
    if share('A') > 0.35: notes.append(f"A grades {share('A'):.0%}: above the usual relative-grading limit of about 30-35% (check your school's rule)")
    if share('AB') > 0.70: notes.append(f"A + B grades {share('AB'):.0%}: above the usual limit of about 70% (check your school's rule)")
    for t, st in stats_t.items():
        xs = [r['tests'][t] for r in rows if t in r['tests']]
        top = sum(1 for x in xs if x >= 95) / len(xs) if xs else 0
        if top >= 0.3 and len(xs) >= 8:
            notes.append(f'{t}: {top:.0%} of students at 95% or more (ceiling: too easy, or answers shared?)')
    return {'name': name, 'n': len(rows), 'totals': totals, 'grades': grades, 'tests': stats_t, 'flags': flags, 'notes': notes,
            'hist': hist([r['total'] for r in rows])}

# ---------------------------------------------------------------- report
def fmt(d):
    if d.get('n', 0) < 2: return f"n {d.get('n', 0)}"
    x = f"n {d['n']}, mean {d['mean']:.1f}, median {d['median']:.1f}, SD {d['sd']:.1f}, range {d['min']:.0f}-{d['max']:.0f}"
    if 'skew' in d: x += f", skew {d['skew']:+.2f}"
    return x

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    paths = []
    for p in [Path(x) for x in a if not x.startswith('--') and (a.index(x) == 0 or not a[a.index(x) - 1].startswith('--'))]:
        paths += sorted(p.rglob('FINAL_attendance_*.xlsx')) if p.is_dir() else [p]
    paths = [p for p in paths if not p.name.startswith('~$')]
    results = []
    for p in paths:
        if p.suffix.lower() == '.csv':
            rows, hours, eng = read_table(p, opt('--total', 'Total'), (opt('--tests', '') or '').split(',') if opt('--tests') else [],
                                          opt('--abs'), int(opt('--hours', 0)) or None, opt('--id', 'id'), opt('--hw'), opt('--att'))
            name = p.stem
        else:
            rows, hours, eng = read_final(p)
            name = p.stem.replace('FINAL_attendance_', '')
        if eng is None:
            print(f'== {name}: formulas could not be calculated (no Excel or LibreOffice found): open and save the file in Excel, then rerun'); continue
        r = check_class(name, rows, hours); results.append(r)
        g = ', '.join(f'{k} {r["grades"][k]}' for k in sorted(r['grades'], key=lambda k: GRADE_ORDER.index(k) if k in GRADE_ORDER else 99))
        print(f"== {name}: totals {fmt(r['totals'])}")
        print(f'     grades: {g}')
        for t, st in r['tests'].items(): print(f'     {t}: {fmt(st)}')
        for nte in r['notes']: print(f'     note: {nte}')
        k = collections.Counter(f[1] for f in r['flags'])
        print(f"     to look at: {len({f[0] for f in r['flags']})} students" + (f" ({', '.join(f'{n} {t}' for t, n in k.items())})" if k else ''))
    if not results: return
    global OUT
    if opt('--out'): OUT = Path(opt('--out'))
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    md = [f'# Grade check {stamp}', '', 'Private: student numbers. Flags are reasons to look again, never proof.', '']
    for r in results:
        md += [f"## {r['name']}", '', f"Totals: {fmt(r['totals'])}", '', '```'] + r['hist'] + ['```', '']
        md += ['| Grade | n |', '|---|---|'] + [f'| {k} | {v} |' for k, v in sorted(r['grades'].items(), key=lambda kv: GRADE_ORDER.index(kv[0]) if kv[0] in GRADE_ORDER else 99)] + ['']
        md += [f'- {t}: {fmt(st)}' for t, st in r['tests'].items()] + [f'- **{x}**' for x in r['notes']] + ['']
        if r['flags']:
            md += ['| Student | Flag | Why |', '|---|---|---|'] + [f'| {sid} | {f} | {w} |' for sid, f, w in r['flags']] + ['']
    (OUT / f'grade_check_{stamp}.md').write_text('\n'.join(md), encoding='utf-8')
    with open(OUT / f'grade_check_{stamp}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh); w.writerow(['class', 'id', 'flag', 'why'])
        for r in results:
            for f in r['flags']: w.writerow([r['name'], *f])
    print(f'Report (student numbers, no names): {OUT / f"grade_check_{stamp}.md"}')
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'attendance'))
        from attendance_compare import record_run
        record_run('grade_check', near=paths[0].parent, classes=len(results), students=sum(r['n'] for r in results),
                   flags=sum(len(r['flags']) for r in results))
    except Exception:
        pass

if __name__ == '__main__':
    main()
