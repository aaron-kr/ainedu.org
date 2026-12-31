"""Attendance check: compare your own attendance file with the school system's export.

    python attendance_compare.py CLASS_FOLDER            # uses CLASS_FOLDER/attendance_classes.json
    python attendance_compare.py CLASS_FOLDER --only ClassA
    python attendance_compare.py CLASS_FOLDER --mode update   # version 2: update absences (see below)

Reads the files, never changes them, and writes to CLASS_FOLDER/_attendance_check/:
    attendance_check.xlsx       real names: for you, to fix the files (do not share)
    attendance_check_anon.xlsx  S01, S02 ... instead of names and IDs: safe to share with a helper or an AI
    anon_key.csv                which code is which student (stays on your computer)
The text printed on screen uses codes only.

Every non-matching mark is listed, with which side is blank or different and a suggested fix.

Version 2, --mode update: everyone starts absent, so any mark that is not "absent" on either side is taken
as the right one, hour by hour. Writes _attendance_check/attendance_update.xlsx: one final mark per class hour,
blue = change the system, red = update your own sheet, plus a list of every change.

Statuses after reading:  P present  L late  A absent  E excused  M partly absent (some periods)
                         N no mark (attendance not taken / cell empty)  ? a mark the script does not know
"""
import csv, json, re, sys, datetime, collections, xml.etree.ElementTree as ET
from pathlib import Path

# ---- run statistics (the same block in every ainedu tool) -------------------
# Each run adds one line (tool, date, seconds, counts; never names) to a stats file:
# $AINEDU_STATS, else the nearest _tool_stats.jsonl in the data folder or above it,
# else ainedu-private/run_stats.jsonl. Set AINEDU_STATS=off to turn it off.
import os as _os, time as _time, json as _json, datetime as _dt
from pathlib import Path as _Path
_T0 = _time.time()
def record_run(tool, near=None, **counts):
    where = _os.environ.get("AINEDU_STATS", "")
    if where.lower() == "off":
        return None
    path = _Path(where) if where else None
    try:
        near = str(near) if near else None
    except Exception:
        near = None
    if path is None and near:
        for d in [_Path(near).resolve(), *_Path(near).resolve().parents]:
            if (d / "_tool_stats.jsonl").exists():
                path = d / "_tool_stats.jsonl"; break
    if path is None:
        path = _Path(_os.environ.get("AINEDU_PRIVATE", _Path.home() / "ainedu-private")) / "run_stats.jsonl"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        line = {"tool": tool, "when": _dt.datetime.now().isoformat(timespec="seconds"),
                "seconds": round(_time.time() - _T0, 1), "folder": _Path(near).name if near else "", **counts}
        with open(path, "a", encoding="utf-8") as f:
            f.write(_json.dumps(line, ensure_ascii=False) + "\n")
        return path
    except OSError:
        return None
# -----------------------------------------------------------------------------

ID_RE = re.compile(r'(?<!\d)(\d{7,10})(?!\d)')
NAME = {'P': 'present', 'L': 'late', 'A': 'absent', 'E': 'excused', 'M': 'partly absent', 'N': 'no mark', '?': 'unknown mark'}

# ---------------------------------------------------------------- reading files
def read_any(p):
    head = open(p, 'rb').read(8)
    if head.startswith(b'PK'):
        import openpyxl
        try:
            wb = openpyxl.load_workbook(p, data_only=True)
            return [(ws.title, [list(r) for r in ws.iter_rows(values_only=True)]) for ws in wb.worksheets]
        except Exception:                                   # some school exports have a broken style table
            return read_xlsx_raw(p)
    if head.startswith(b'\xd0\xcf\x11\xe0'):
        import xlrd
        wb = xlrd.open_workbook(p); out = []
        for sh in wb.sheets():
            out.append((sh.name, [[None if c.ctype == 0 else c.value for c in sh.row(i)] for i in range(sh.nrows)]))
        return out
    if head.startswith(b'%PDF'):
        import pdfplumber, logging
        logging.getLogger('pdfminer').setLevel(logging.ERROR)
        out = []
        with pdfplumber.open(p) as pdf:
            for i, page in enumerate(pdf.pages):
                for j, t in enumerate(page.extract_tables()):
                    out.append((f'p{i+1}t{j+1}', t))
        return out
    if head.lstrip().startswith(b'<'):                      # Excel 2003 XML ("xls" from some systems)
        S = '{urn:schemas-microsoft-com:office:spreadsheet}'
        out = []
        for ws in ET.parse(p).getroot().iter(S + 'Worksheet'):
            rows = []
            for r in ws.iter(S + 'Row'):
                row = []
                for c in r.iter(S + 'Cell'):
                    if c.get(S + 'Index'):
                        row += [None] * (int(c.get(S + 'Index')) - 1 - len(row))
                    d = c.find(S + 'Data')
                    row.append(None if d is None else ''.join(d.itertext()))
                    row += [None] * int(c.get(S + 'MergeAcross') or 0)
                rows.append(row)
            out.append((ws.get(S + 'Name'), rows))
        return out
    raise ValueError(f'unknown file type: {p}')

def read_xlsx_raw(p):
    """Values only, straight from the sheet XML (no styles)."""
    import zipfile
    N = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    z = zipfile.ZipFile(p)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(N + 'si'):
            shared.append(''.join(t.text or '' for t in si.iter(N + 't')))
    out = []
    for name in sorted(n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$', n)):
        rows = []
        for r in ET.fromstring(z.read(name)).iter(N + 'row'):
            ri = int(r.get('r', len(rows) + 1))
            while len(rows) < ri - 1: rows.append([])
            row = []
            for c in r.iter(N + 'c'):
                col = re.match(r'[A-Z]+', c.get('r', '')).group(0) if c.get('r') else None
                if col:
                    j = 0
                    for ch in col: j = j * 26 + ord(ch) - 64
                    row += [None] * (j - 1 - len(row))
                v = c.find(N + 'v'); typ = c.get('t')
                if typ == 's' and v is not None: val = shared[int(v.text)]
                elif typ == 'inlineStr': val = ''.join(x.text or '' for x in c.iter(N + 't'))
                else: val = None if v is None else v.text
                row.append(val)
            rows.append(row)
        out.append((name.rsplit('/', 1)[1], rows))
    return out

def s(v):
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return str(v).strip()

def cell(rows, i, j):
    return rows[i][j] if i < len(rows) and j < len(rows[i]) else None

def parse_date(v, year):
    """'09/01 (화) 8', '9/22 (3rd)', '09-01', '09\\n07', datetime -> 'MM-DD' or None."""
    if isinstance(v, (datetime.date, datetime.datetime)): return v.strftime('%m-%d')
    m = re.match(r'^\s*(\d{1,2})\s*[/\-.\n]\s*(\d{1,2})(?!\d)', s(v).replace('\r', ''))
    if not m: return None
    mo, d = int(m.group(1)), int(m.group(2))
    if not (1 <= mo <= 12 and 1 <= d <= 31): return None
    if isinstance(v, str) and re.match(r'^\d+\.\d+$', v.strip()): return None   # 1.0, 50.0
    return f'{mo:02d}-{d:02d}'

def L(j):
    out = ''; j += 1
    while j: j, r = divmod(j - 1, 26); out = chr(65 + r) + out
    return out

def sheet_with_students(sheets, want=None):
    if want is not None:
        for name, rows in sheets:
            if name == want: return rows
    best = max(sheets, key=lambda sh: sum(1 for r in sh[1] for c in r[:12] if ID_RE.fullmatch(s(c))))
    return best[1]

def id_column(rows, prefer=None):
    cnt = collections.Counter()
    for r in rows:
        for j, c in enumerate(r[:15]):
            if ID_RE.fullmatch(s(c)): cnt[j] += 1
    if not cnt: return None
    if prefer:   # several ID-like columns (e.g. ID and phone): take the one that matches the other file
        return max(cnt, key=lambda j: (sum(1 for r in rows if j < len(r) and s(r[j]) in prefer), cnt[j]))
    return cnt.most_common(1)[0][0]

def header_row(rows, words=('성명', '이름', '학번', 'Name')):
    for i, r in enumerate(rows[:30]):
        if any(s(c).replace(' ', '') in words or s(c).startswith('학과  이름') for c in r): return i
    return None

def name_column(rows, hdr, idc):
    if hdr is not None:
        for j, c in enumerate(rows[hdr]):
            if s(c).replace(' ', '') in ('성명', '이름', 'Name'): return j
    # no exact header: the column next to the student numbers that holds the most name-like text
    # (some school exports put the name to the left, under "학과 / 이름(학번)")
    looks = lambda v: bool(re.fullmatch(r'[가-힣]{2,5}|[A-Za-z][A-Za-z .,\'-]{2,40}', s(v)))
    sid_rows = [i for i, r in enumerate(rows) if idc < len(r) and re.fullmatch(r'\d{6,}(\.0)?', s(r[idc]))]
    best, score = idc + 1, 0
    for j in (idc + 1, idc - 1, idc + 2, idc - 2):
        if j < 0: continue
        n = sum(1 for i in sid_rows if j < len(rows[i]) and looks(rows[i][j]))
        if n > score: best, score = j, n
    return best

# ---------------------------------------------------------------- reducing marks
def reduce(vals):
    v = [x for x in vals if x != 'N']
    if not v: return 'N'
    if '?' in v: return '?'
    has = set(v)
    if has <= {'E', 'A'} and 'E' in has: return 'E'
    if has == {'A'}: return 'A'
    if 'L' in has: return 'M' if 'A' in has else 'L'
    if 'A' in has: return 'M'
    if 'E' in has: return 'E'
    return 'P'

def to_status(v, symbols, blank='N'):
    t = s(v)
    if t == '': return blank
    return symbols.get(t, symbols.get(t.lower(), '?'))

# ---------------------------------------------------------------- the system exports
SYMBOLS = {
    'six_cells': {'·': 'P', 'X': 'L', '/': 'A', '○': 'E'},
    'circles':   {'○': 'P', '△': 'L', 'X': 'A', '/': 'A', '◎': 'E', '공': 'E'},
    'pdf_grid':  {'/': 'A', 'X': 'L', '○': 'E', '△': 'L'},
    'code_string': {'.': 'P', 'X': 'A', '_': 'N', 'L': 'L', 'E': 'E', '△': 'L', 'O': 'E'},
    'mine': {'.': 'P', '..': 'P', 'o': 'P', 'x': 'L', 'ㅌ': 'L', '#': 'L', '/': 'A', 'e': 'E', 'ㄷ': 'E', '◆': 'E', '♦': 'E', 'm': 'M'},
}

def student_rows(rows, idc, name_of=None):
    out = []
    for i, r in enumerate(rows):
        m = ID_RE.fullmatch(s(cell(rows, i, idc))) if idc is not None else None
        if m: out.append(i)
    return out

def system_six_cells(path, cfg):
    rows = sheet_with_students(read_any(path), cfg.get('sheet'))
    hdr = header_row(rows); idc = id_column(rows); nc = name_column(rows, hdr, idc)
    cols = {j: parse_date(c, cfg['year']) for j, c in enumerate(rows[hdr])}
    cols = {j: d for j, d in cols.items() if d}
    out = {}
    for i in student_rows(rows, idc):
        per = collections.defaultdict(list)
        for j, d in cols.items(): per[d].append(to_status(cell(rows, i, j), SYMBOLS['six_cells']))
        out[s(rows[i][idc])] = {'name': s(cell(rows, i, nc)), 'dates': {d: reduce(v) for d, v in per.items()},
                                'raw': {d: ''.join(s(cell(rows, i, j)) or '_' for j in cols if cols[j] == d) for d in per}}
    return out

def system_circles(path, cfg):
    rows = sheet_with_students(read_any(path), cfg.get('sheet'))
    hdr = next(i for i, r in enumerate(rows) if any(s(c) == '학번' for c in r))
    idc = id_column(rows); nc = idc + 1
    dates, cur = {}, None
    per_row = rows[hdr + 1]
    for j in range(max(len(rows[hdr]), len(per_row))):
        d = parse_date(cell(rows, hdr, j), cfg['year'])
        if d: cur = d
        if cur and re.match(r'^주\d', s(cell(rows, hdr + 1, j))): dates[j] = cur
    out = {}
    for i in student_rows(rows, idc):
        per = collections.defaultdict(list)
        for j, d in dates.items(): per[d].append(to_status(cell(rows, i, j), SYMBOLS['circles']))
        out[s(rows[i][idc])] = {'name': s(cell(rows, i, nc)), 'dates': {d: reduce(v) for d, v in per.items()},
                                'raw': {d: ''.join(s(cell(rows, i, j)) or '_' for j in dates if dates[j] == d) for d in per}}
    return out

def system_pdf_grid(path, cfg):
    out = {}
    for _, rows in read_any(path):
        if not rows or len(rows) < 5: continue
        mon = {}; day = {}
        for j, c in enumerate(rows[0]):
            m = re.match(r'(\d{1,2})월', s(c))
            if m: mon[j] = int(m.group(1))
        for j, c in enumerate(rows[2]):
            m = re.match(r'(\d{1,2})일', s(c))
            if m: day[j] = int(m.group(1))
        cols, cm, cd = {}, None, None
        for j in range(1, len(rows[3])):
            cm = mon.get(j, cm); cd = day.get(j, cd)
            if cm and cd and s(rows[3][j]).isdigit(): cols[j] = f'{cm:02d}-{cd:02d}'
        for r in rows[4:]:
            m = re.search(r'([^\s()]+)\((\d{7,10})\)\s*$', s(r[0]))
            if not m: continue
            per = collections.defaultdict(list)
            for j, d in cols.items(): per[d].append(to_status(cell([r], 0, j), SYMBOLS['pdf_grid'], blank='P'))
            out[m.group(2)] = {'name': m.group(1), 'dates': {d: reduce(v) for d, v in per.items()},
                               'raw': {d: ''.join(s(cell([r], 0, j)) or '·' for j in cols if cols[j] == d) for d in per}}
    return out

def system_code_string(path, cfg):
    rows = sheet_with_students(read_any(path), cfg.get('sheet'))
    hdr = header_row(rows, ('학번', '성명')); h = [s(c) for c in rows[hdr]]
    idc, nc, dc = h.index('학번'), h.index('성명'), h.index('상세내용')
    per_week = cfg.get('periods_per_week', 3)
    out = {}
    for r in rows[hdr + 1:]:
        if not ID_RE.fullmatch(s(cell([r], 0, idc))): continue
        code = s(r[dc]); dates, raw = {}, {}
        for w in range(0, len(code), per_week):
            lab = f'W{w // per_week + 1:02d}'
            dates[lab] = reduce([to_status(ch, SYMBOLS['code_string']) for ch in code[w:w + per_week]])
            raw[lab] = code[w:w + per_week]
        out[s(r[idc])] = {'name': s(r[nc]), 'dates': dates, 'raw': raw}
    return out

def system_print_form(path, cfg):
    """Print-form export: one date per week in a row, a holiday shown as '*' with the make-up date below it.
    Blank = present, one '/' per hour absent, '#' = late."""
    rows = sheet_with_students(read_any(path), cfg.get('sheet'))
    hdr = max(range(min(20, len(rows))), key=lambda i: sum(1 for c in rows[i] if re.match(r'^\d{1,2}/\d{1,2}$', s(c))))
    cols = {}
    for j, c in enumerate(rows[hdr]):
        d = parse_date(c, cfg['year'])
        if not d and s(c) == '*': d = parse_date(cell(rows, hdr + 1, j), cfg['year'])   # holiday: make-up date
        if d: cols[j] = d
    hours = cfg.get('hours_per_class', 3)
    idc = id_column(rows[hdr + 1:])
    namerow = 1 if s(cell(rows, hdr + 1, idc)) in ('성명', '이름') else 0     # name sits on the row under the ID
    out = {}
    for i in range(hdr + 1, len(rows)):
        sid = s(cell(rows, i, idc))
        if not ID_RE.fullmatch(sid): continue
        nm = s(cell(rows, i + namerow, idc)) if namerow else ''
        dates, raw = {}, {}
        for j, d in cols.items():
            v = s(cell(rows, i, j)); raw[d] = v or '·'
            a, late = v.count('/'), v.count('#')
            if not v: st = 'P'
            elif a >= hours: st = 'A'
            elif a and late: st = 'M'
            elif a: st = 'M'
            elif late: st = 'L'
            else: st = '?'
            dates[d] = st
        out[sid] = {'name': nm, 'dates': dates, 'raw': raw}
    return out

def system_roster(path, cfg):
    rows = sheet_with_students(read_any(path), cfg.get('sheet'))
    hdr = header_row(rows); idc = id_column(rows); nc = name_column(rows, hdr, idc)
    return {s(rows[i][idc]): {'name': s(cell(rows, i, nc)), 'dates': {}, 'raw': {}} for i in student_rows(rows, idc)}

SYSTEMS = {'print_form': system_print_form, 'six_cells': system_six_cells, 'circles': system_circles, 'pdf_grid': system_pdf_grid, 'code_string': system_code_string, 'roster': system_roster}

# ---------------------------------------------------------------- your own file
def mine(path, cfg, sys_data):
    """Find your mark columns, give each a date (from its header, or by best fit with the system)."""
    rows = sheet_with_students(read_any(path), cfg.get('sheet'))
    sym = SYMBOLS['circles'] if cfg.get('my_symbols') == 'circles' else SYMBOLS['mine']
    is_mine = sym is SYMBOLS['mine']
    own = set(sym) - (set(SYMBOLS['six_cells']) if is_mine else set())   # marks only you use
    if cfg.get('mode') == 'update' and is_mine:
        sym = dict(sym, **{'◆': 'D', '♦': 'D'})   # keep ◆ as its own mark: your formula gives it its own cost
    idc = id_column(rows, prefer=set(sys_data)); hdr = header_row(rows); nc = name_column(rows, hdr, idc)
    srows = student_rows(rows, idc)
    first = srows[0] if srows else len(rows)
    width = max(len(r) for r in rows)
    markcols = []
    for j in range(width):
        if j in (idc, nc): continue
        vals = [s(cell(rows, i, j)) for i in srows]
        vals = [v for v in vals if v]
        if not vals: continue
        in_sym = sum(v in sym or v.lower() in sym for v in vals)
        mine_only = sum(v in own or v.lower() in own for v in vals)
        system_like = sum(v in ('·', 'X', '○') for v in vals) if is_mine else 0
        if in_sym >= 0.6 * len(vals) and mine_only > system_like: markcols.append(j)
    # ainedu.org template: a "kind" row (A = class hour, H = homework, ...) says exactly which columns are hours
    for i in range(first):
        kinds = [s(c) for c in rows[i]]
        if kinds.count('A') >= 4 and any(k in kinds for k in ('H', 'MID', 'FIN')):
            markcols = [j for j, k in enumerate(kinds) if k == 'A']
            break
    # header dates
    hdates = {}
    for j in markcols:
        for i in range(first):
            d = parse_date(cell(rows, i, j), cfg['year'])
            if not d and re.fullmatch(r'W\d\d', s(cell(rows, i, j))): d = s(cell(rows, i, j))   # week labels such as W01
            if d: hdates[j] = d
    weeklab, weekdated = {}, set()
    if cfg.get('date_header') == 'nearest':        # date (or "3주") written at the start of each week's block
        allh, allw = {}, {}
        for i in range(first):
            for j, c in enumerate(rows[i]):
                d = parse_date(c, cfg['year'])
                if d: allh[j] = d
                m = re.fullmatch(r'(\d{1,2})\s*주(차)?', s(c))
                if m: allw[j] = int(m.group(1))
        for j in markcols:
            k = [x for x in allh if x <= j]
            if k: hdates[j] = allh[max(k)]
            w = [x for x in allw if x <= j]
            if w: weeklab[j] = allw[max(w)]
    # "3주" and no date: week 1 is the system's first class day
    sd0 = sorted(d for d in {d for st in sys_data.values() for d in st['dates']} if re.match(r'\d\d-\d\d$', d))
    if sd0:
        first_day = datetime.date(cfg['year'], int(sd0[0][:2]), int(sd0[0][3:]))
        for j, w in weeklab.items():
            if j not in hdates: hdates[j] = (first_day + datetime.timedelta(days=7 * (w - 1))).strftime('%m-%d'); weekdated.add(j)
    # a header date the system does not have, but a day or two off: use the system's (typo in the header)
    sdates = sorted({d for st in sys_data.values() for d in st['dates']})
    snapped = {}
    def dnum(d): return datetime.date(cfg['year'], int(d[:2]), int(d[3:])).toordinal()
    for j, d in list(hdates.items()):
        if sdates and d not in sdates and re.match(r'\d\d-\d\d$', d):
            near = min(sdates, key=lambda x: abs(dnum(x) - dnum(d)) if re.match(r'\d\d-\d\d$', x) else 99)
            if re.match(r'\d\d-\d\d$', near) and abs(dnum(near) - dnum(d)) <= 3:
                snapped[j] = d; hdates[j] = near
    for col, d in (cfg.get('column_dates') or {}).items():   # your own override, e.g. {"AQ": "10-27"}
        for j in markcols:
            if L(j) == col: hdates[j] = d
    # blocks: a column right next to the previous one is a second check of the same day
    blocks = []
    for j in markcols:
        if blocks and j - blocks[-1]['cols'][-1] == 1 and (j not in hdates or hdates.get(blocks[-1]['cols'][-1]) == hdates[j]) \
                and cfg.get('date_header') != 'nearest':
            blocks[-1]['cols'].append(j)
        elif blocks and cfg.get('date_header') == 'nearest' and (
                (j in hdates and blocks[-1]['date'] == hdates[j]) or
                (j not in hdates and j in weeklab and blocks[-1].get('week') == weeklab[j])):
            blocks[-1]['cols'].append(j)
        else:
            blocks.append({'cols': [j], 'date': hdates.get(j), 'week': weeklab.get(j),
                           'how': ('header, was ' + snapped[j]) if j in snapped else ('week number' if j in weekdated else ('header' if j in hdates else None))})
    students = {}
    for i in srows:
        sid = s(rows[i][idc])
        students[sid] = {'name': s(cell(rows, i, nc)), 'blocks': [
            [to_status(cell(rows, i, j), sym) for j in b['cols']] for b in blocks],
            'rawb': [''.join(s(cell(rows, i, j)) or '_' for j in b['cols']) for b in blocks]}
    align(blocks, students, sys_data)
    for b in blocks:
        if not b['date']:
            b['date'] = f"col {L(b['cols'][0])}"; b['how'] = 'no date found'
    for st in students.values():
        per = collections.defaultdict(list); raw = collections.defaultdict(str)
        for b, v, r in zip(blocks, st['blocks'], st['rawb']):
            if b['date']: per[b['date']] += v; raw[b['date']] += r
        st['dates'] = {d: reduce(v) for d, v in per.items()}; st['raw'] = dict(raw)
    return students, blocks

def agreement(block_i, date, students, sys_data):
    same = both = 0
    for sid, st in students.items():
        a = reduce(st['blocks'][block_i]); b = sys_data.get(sid, {}).get('dates', {}).get(date, 'N')
        if a == 'N' or b == 'N': continue
        both += 1; same += (a == b)
    return (same / both if both else 0.0), both

def align(blocks, students, sys_data):
    """Undated blocks get the system date that fits best, keeping the left-to-right order of the file."""
    sdates = sorted({d for st in sys_data.values() for d in st['dates']})
    if not sdates or not blocks: return
    for i, b in enumerate(blocks):
        if b['date']: b['fit'] = agreement(i, b['date'], students, sys_data)
    free = [i for i, b in enumerate(blocks) if not b['date']]
    if not free: return
    # dynamic programming over blocks; each undated block takes a date after the previous block's date
    NEG = -1e9
    allblocks = blocks
    blocks = [b for b in blocks if not b['date'] or b['date'] in sdates]
    pos = {id(b): i for i, b in enumerate(allblocks)}
    n = len(blocks)
    idx = {d: k for k, d in enumerate(sdates)}
    best = [[NEG] * len(sdates) for _ in range(n)]; back = [[None] * len(sdates) for _ in range(n)]
    for i, b in enumerate(blocks):
        for k, d in enumerate(sdates):
            if b['date'] and b['date'] != d: continue
            sc = agreement(pos[id(b)], d, students, sys_data)[0] if not b['date'] else 1.0
            if i == 0:
                best[i][k] = sc; continue
            # same date as the block before is allowed (one day split over columns) at a small cost
            near = i > 0 and b['cols'][0] - blocks[i - 1]['cols'][0] <= 2
            prev = [(best[i - 1][q] - (0.1 if q == k else 0), q) for q in range(k + (1 if near else 0))]
            if not prev: continue
            pv, pq = max(prev)
            if pv <= NEG / 2: continue
            best[i][k] = pv + sc; back[i][k] = pq
    k = max(range(len(sdates)), key=lambda q: best[n - 1][q])
    if best[n - 1][k] <= NEG / 2: return
    for i in range(n - 1, -1, -1):
        if not blocks[i]['date']:
            blocks[i]['date'] = sdates[k]; blocks[i]['how'] = 'best fit'
            bi = pos[id(blocks[i])]
            scores = sorted((agreement(bi, d, students, sys_data)[0] for d in sdates), reverse=True)
            blocks[i]['fit'] = agreement(bi, sdates[k], students, sys_data)
            blocks[i]['scores'] = {d: round(agreement(bi, d, students, sys_data)[0], 2) for d in sdates}
            blocks[i]['margin'] = scores[0] - (scores[1] if len(scores) > 1 else 0)
        k = back[i][k] if back[i][k] is not None else k
    for b in blocks:     # too few of your marks in the column to tell which day it is
        own = sum(1 for st in students.values() if reduce(st['blocks'][pos[id(b)]]) != 'N')
        if b.get('how') == 'best fit' and own < 5:
            b['date'] = None; b['how'] = None

# ---------------------------------------------------------------- comparing
def verdict(a, b, truth):
    """a = your file, b = system. Returns (kind, what to do)."""
    if a == 'N':
        return ('your file blank', f'Copy the system mark ({NAME[b]}) into your file, or check' if truth == 'system'
                else f'You have no mark; system says {NAME[b]}. Check and fill your file')
    if b == 'N':
        return ('system blank', f'Enter {NAME[a]} in the system')
    if a == 'E': return ('excuse only in your file', f'Change the system from {NAME[b]} to excused (공결)')
    if b == 'E': return ('excuse only in system', 'Add the excuse to your file (probably updated in the app only)')
    if a == '?' or b == '?': return ('unknown mark', 'Look at the cell: the script does not know this mark')
    fix = 'Fix the system' if truth == 'mine' else 'Fix your file'
    return ('different', f'{fix}: you {NAME[a]}, system {NAME[b]}')

def compare(cls, folder):
    cfg = dict(cls); cfg.setdefault('year', 2026)
    sys_path = folder / cfg['system']
    sys_data = SYSTEMS[cfg['system_format']](sys_path, cfg)
    my_data, blocks = ({}, [])
    if cfg.get('mine'):
        my_data, blocks = mine(folder / cfg['mine'], cfg, sys_data)
    truth = cfg.get('truth', 'mine')
    dates = sorted({d for st in sys_data.values() for d in st['dates']} | {d for st in my_data.values() for d in st['dates']})
    my_dates = {b['date'] for b in blocks if b['date']}
    ids = sorted(set(sys_data) | set(my_data), key=lambda x: (x not in my_data, x))
    issues, grid, roster, kinds = [], {}, [], {}
    for sid in ids:
        a_st, b_st = my_data.get(sid), sys_data.get(sid)
        nm = (a_st or b_st)['name']
        if cfg.get('mine') and not a_st: roster.append((sid, nm, 'only in the system'))
        if not b_st: roster.append((sid, nm, 'only in your file'))
        row = {}
        for d in dates:
            a = a_st['dates'].get(d, 'N') if a_st else 'N'
            b = b_st['dates'].get(d, 'N') if b_st else 'N'
            ar = a_st['raw'].get(d, '') if a_st else ''; br = b_st['raw'].get(d, '') if b_st else ''
            if not cfg.get('mine'):          # system only: list what is not a plain "present"
                ok = b == 'P'
                kind, todo = ('not run', cfg.get('not_run_rule', 'Attendance not taken: decide the mark')) if b == 'N' else \
                             (NAME[b], 'Check against your notes and messages')
            elif cfg['system_format'] == 'roster':     # the export has no attendance: list your own marks
                ok = a in ('P', 'N')
                kind, todo = ('your mark only', 'The system export has no attendance: check it in the school system')
            else:
                ok = a == b or (truth == 'system' and a == 'N' and b == 'P')
                if not a_st or not b_st: ok = True     # roster problems are listed separately
                kind, todo = verdict(a, b, truth) if not ok else ('', '')
                if not ok and d.startswith('col '):
                    ok = a in ('P', 'N')
                    kind, todo = 'your mark, date unknown', f'Column {d[4:]} has no date: find the day and check the system'
                elif not ok and truth == 'system' and a == 'N':
                    kind, todo = 'system only', f'For your records: system says {NAME[b]}'
                if not ok and a == 'N' and d not in my_dates:
                    if truth == 'system':              # your file is not meant to have this day
                        ok = b == 'P'
                        kind, todo = 'system only', f'For your records: system says {NAME[b]}'
                    else:
                        kind = 'no column in your file for this date'
            row[d] = (a, b, ar, br, ok)
            if not ok:
                issues.append((sid, nm, d, NAME[a] if cfg.get('mine') else '', ar, NAME[b], br, kind, todo))
                kinds[(sid, d)] = kind
        grid[sid] = (nm, row)
    return {'cfg': cfg, 'kinds': kinds, 'dates': dates, 'grid': grid, 'issues': issues, 'roster': roster, 'blocks': blocks,
            'n_mine': len(my_data), 'n_sys': len(sys_data)}

# ---------------------------------------------------------------- version 2: update absences
# Everyone starts as absent, so a mark that is not "absent" was put there on purpose.
# Per class hour: if either side has a non-absent mark, that mark wins.
#   blue = change the system (your mark wins over the system's absence)
#   red  = the system has a non-absent mark your sheet does not show (update your sheet)
# If both sides have different non-absent marks, the "truth" side wins (blue if that is yours).
PERIOD_SHOW = {'P': '.', 'L': 'x', 'A': '/', 'E': 'e', 'D': '◆', 'N': ''}
NONABS = ('P', 'L', 'E', 'D')

def sys_periods(fmt, raw, n):
    """The system's marks for one class day as n hour marks (P L A E N)."""
    raw = raw or ''
    if fmt == 'print_form':                                       # one cell a day: one '/' per hour absent, '#' late
        if raw in ('·', ''): return ['P'] * n
        a = min(raw.count('/'), n); l = min(raw.count('#'), n - a)
        return ['A'] * a + ['L'] * l + ['P'] * (n - a - l)
    if fmt == 'six_cells':                                       # two half-hour cells per hour
        cells = ['N' if ch == '_' else to_status(ch, SYMBOLS['six_cells']) for ch in raw]
        k = max(1, len(cells) // n); out = []
        for h in range(n):
            part = [c for c in cells[h * k:(h + 1) * k] if c != 'N']
            if not part: out.append('N')
            elif all(c == 'A' for c in part): out.append('A')
            elif 'A' in part or 'L' in part: out.append('L')    # missed part of the hour: late
            elif 'E' in part: out.append('E')
            else: out.append('P')
        return out
    sym = {'circles': SYMBOLS['circles'], 'pdf_grid': SYMBOLS['pdf_grid'], 'code_string': SYMBOLS['code_string']}.get(fmt, {})
    out = []
    for ch in raw:
        if ch == '_': out.append('N')
        elif ch == '·': out.append('P')                     # PDF grid: a blank cell = present
        else:
            v = to_status(ch, sym); out.append('N' if v == '?' else v)
    out = (out + ['N'] * n)[:n]
    return out

def my_periods(vals, n):
    """Your marks for one day (one, two or n columns) as n hour marks.
    One column: the whole day (late = the first hour late). Two columns: start of class + a later check
    (the later one counts for the last hour)."""
    vals = ['N' if v in ('M', '?') else v for v in vals]
    if not vals: return ['N'] * n
    def spread(v, k):
        if k <= 0: return []
        return (['L'] + ['P'] * (k - 1)) if v == 'L' else [v] * k
    if len(vals) >= n: return vals[:n]
    if len(vals) == 1: return spread(vals[0], n)
    return spread(vals[0], n - len(vals) + 1) + vals[1:]

def merge_hour(m, s, truth):
    """m = your mark, s = system mark -> (final, colour) with colour in (None, 'blue', 'red')."""
    if m == 'N': return s, None
    if s == 'N': return m, ('blue' if m != 'A' else None)
    if m == s: return m, None
    if m in NONABS and s == 'A': return m, 'blue'
    if m == 'A' and s in NONABS: return s, 'red'
    if m == 'D' and s == 'P': return 'P', None                 # ◆ only replaces a late or an absence
    if truth == 'mine': return m, 'blue'
    return s, 'red'

def update_absences(cls, folder):
    """Version 2: one final mark per class hour, coloured by which side has to change."""
    cfg = dict(cls); cfg.setdefault('year', 2026); cfg['mode'] = 'update'
    n = cfg.get('hours_per_class') or cfg.get('periods_per_week') or 3
    sys_data = SYSTEMS[cfg['system_format']](folder / cfg['system'], cfg)
    my_data, blocks = ({}, [])
    if cfg.get('mine'):
        my_data, blocks = mine(folder / cfg['mine'], cfg, sys_data)
    truth = cfg.get('truth', 'mine')
    dates = sorted({d for st in sys_data.values() for d in st['dates']})
    taken = {d: any(sys_periods(cfg['system_format'], st['raw'].get(d, ''), n) != ['N'] * n for st in sys_data.values()) for d in dates}
    ids = list(my_data) + [x for x in sys_data if x not in my_data]
    rows, changes = {}, []
    for sid in ids:
        a_st, b_st = my_data.get(sid), sys_data.get(sid)
        nm = (a_st or b_st)['name']
        mine_by_date = collections.defaultdict(list)
        if a_st:
            for b, v in zip(blocks, a_st['blocks']):
                if b['date'] in taken: mine_by_date[b['date']] += v
        out = []
        for d in dates:
            sp = sys_periods(cfg['system_format'], b_st['raw'].get(d, '') if b_st else '', n)
            mp = my_periods(mine_by_date.get(d, []), n)
            ov = (cfg.get('overrides') or {}).get(sid, {}).get(d)   # "overrides": {"<학번>": {"09-02": "x"}} or "x.x" per hour
            if ov:
                one = lambda ch: to_status(ch, SYMBOLS['mine'])
                mp = [one(ch) for ch in ov][:n] if len(ov) == n else my_periods([one(ov)], n)
            for h in range(n):
                if not taken[d]:                                   # the system has no attendance at all that day
                    f, col = (mp[h] if mp[h] != 'N' else 'P'), 'grey'
                else:
                    f, col = merge_hour(mp[h], sp[h], truth)
                if f == 'N':
                    f, col = 'N', 'yellow'
                out.append((f, col, mp[h], sp[h]))
                if col in ('blue', 'red'):
                    changes.append((sid, nm, d, h + 1, NAME.get(mp[h], mp[h]), NAME.get(sp[h], sp[h]), PERIOD_SHOW[f], col))
        rows[sid] = (nm, out)
    return {'cfg': cfg, 'dates': dates, 'hours': n, 'rows': rows, 'changes': changes, 'taken': taken,
            'n_mine': len(my_data), 'n_sys': len(sys_data), 'blocks': blocks}

NAME['D'] = '◆ (your mark)'
UFILL = {'blue': 'BFDBFE', 'red': 'FECACA', 'grey': 'E5E7EB', 'yellow': 'FDE68A'}

def write_update_book(results, path, codes=None):
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment
    from openpyxl.utils import get_column_letter
    fill = lambda k: PatternFill('solid', fgColor=UFILL[k])
    bold = Font(bold=True)
    who = (lambda sid, nm: (codes[sid], '')) if codes else (lambda sid, nm: (sid, nm))
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Summary'
    ws.append(['Attendance: update absences (version 2)', datetime.date.today().isoformat()]); ws['A1'].font = Font(bold=True, size=14)
    ws.append(['Rule: everyone starts absent, so any mark that is not "absent" (on either side) is the right one.'])
    ws.append([]); ws.append(['Class', 'Students (you / system)', 'Class days', 'Hours', 'Blue: change in the system', 'Red: update your sheet', 'Days to check'])
    for c in ws[4]: c.font = bold
    for r in results:
        k = collections.Counter(x[7] for x in r['changes'])
        ws.append([r['cfg']['name'], f"{r['n_mine']} / {r['n_sys']}", len(r['dates']), len(r['dates']) * r['hours'], k['blue'], k['red'],
                   'no attendance in the system: ' + ', '.join(d for d in r['dates'] if not r['taken'][d]) if not all(r['taken'].values()) else ''])
    ws.append([]); ws.append(['Colours']); ws.cell(ws.max_row, 1).font = bold
    for k, t in [('blue', 'blue: your mark is not "absent" but the system says absent (or has no mark): change the system'),
                 ('red', 'red: the system has a present / late / excused mark where your sheet says absent: update your sheet'),
                 ('grey', 'grey: the system has no attendance at all that day: your mark is used (present if you have none). Enter the day in the system if it needs one'),
                 ('yellow', 'yellow: no mark on either side on a day the system took attendance: check')]:
        ws.append([t]); ws.cell(ws.max_row, 1).fill = fill(k)
    ws.append(['Marks: . present  x late  / absent  e excused  ◆ your own ◆ mark (kept as you wrote it)'])
    ws.column_dimensions['A'].width = 30
    for col in 'BCDEF': ws.column_dimensions[col].width = 24
    for r in results:
        nm = r['cfg']['name'][:22]; n = r['hours']
        g = wb.create_sheet(f'{nm} marks'); g.freeze_panes = 'D3'
        g.append(['', '', ''] + [d for d in r['dates'] for _ in range(n)])
        g.append(['No', 'ID' if not codes else 'Code', 'Name'] + [h + 1 for _ in r['dates'] for h in range(n)])
        for c in list(g[1]) + list(g[2]): c.font = bold
        for i, (sid, (name, out)) in enumerate(r['rows'].items(), 1):
            a, b = who(sid, name)
            g.append([i, a, b] + [PERIOD_SHOW[f] for f, *_ in out])
            for k, (f, col, _, _) in enumerate(out):
                c = g.cell(g.max_row, 4 + k); c.alignment = Alignment(horizontal='center')
                if col: c.fill = fill(col)
        g.column_dimensions['B'].width = 12; g.column_dimensions['C'].width = 14
        for k in range(len(r['dates']) * n): g.column_dimensions[get_column_letter(4 + k)].width = 3.2
        s2 = wb.create_sheet(f'{nm} changes'); s2.freeze_panes = 'A2'
        s2.append(['ID' if not codes else 'Code', 'Name', 'Date', 'Hour', 'Your mark', 'System', 'Final', 'Do this', 'Done?'])
        for c in s2[1]: c.font = bold
        for sid, name, d, h, m, s, f, col in sorted(r['changes'], key=lambda x: (x[7], x[2], x[0], x[3])):
            x, y = who(sid, name)
            s2.append([x, y, d, h, m, s, f, 'change the system' if col == 'blue' else 'update your sheet', ''])
            s2.cell(s2.max_row, 8).fill = fill(col)
        s2.auto_filter.ref = s2.dimensions
        for col, w in zip('ABCDEFGHI', (12, 14, 8, 6, 16, 16, 7, 20, 7)): s2.column_dimensions[col].width = w
    wb.save(path)

# ---------------------------------------------------------------- writing
FILL = {'different': 'F8B4B4', 'your file blank': 'FED7AA', 'system blank': 'BFDBFE',
        'excuse only in your file': 'DDD6FE', 'excuse only in system': 'DDD6FE', 'unknown mark': 'FDE68A',
        'no column in your file for this date': 'FFEDD5', 'system only': 'E0F2FE', 'your mark only': 'FEF3C7', 'your mark, date unknown': 'FEF3C7', 'not run': 'BFDBFE', 'roster': 'E5E7EB', 'sys': 'FECACA'}
SHOW = {'P': '.', 'L': 'x', 'A': '/', 'E': 'e', 'M': 'm', 'N': '', '?': '?'}

def write_book(results, path, codes=None):
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment
    from openpyxl.utils import get_column_letter
    fill = lambda k: PatternFill('solid', fgColor=FILL[k])
    bold = Font(bold=True)
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Summary'
    who = (lambda sid, nm: (codes[sid], '')) if codes else (lambda sid, nm: (sid, nm))
    ws.append(['Attendance check', datetime.date.today().isoformat()]); ws['A1'].font = Font(bold=True, size=14)
    ws.append([]); ws.append(['Class', 'Your file', 'System', 'Reference', 'Students (you / system)', 'Issues', 'Roster differences'])
    for c in ws[3]: c.font = bold
    for r in results:
        c = r['cfg']
        ws.append([c['name'], c.get('mine', '(none)'), c['system'], 'your file' if c.get('truth', 'mine') == 'mine' else 'system',
                   f"{r['n_mine']} / {r['n_sys']}", len(r['issues']), len(r['roster'])])
    ws.append([]); ws.append(['Colours']); ws.cell(ws.max_row, 1).font = bold
    for k in ['different', 'your file blank', 'no column in your file for this date', 'system blank', 'excuse only in your file', 'unknown mark']:
        ws.append([k]); ws.cell(ws.max_row, 1).fill = fill(k)
    ws.append(['Where the two sides differ a cell shows "your file | system": LEFT of the bar = your own file, RIGHT = the school system.'])
    ws.append(['Marks: . present  x late  / absent  e excused  m partly absent (missed some of the day\'s hours, not all)  – no mark'])
    ws.append([]); ws.append(['Your columns and the dates given to them (check the "best fit" ones)']); ws.cell(ws.max_row, 1).font = bold
    ws.append(['Class', 'Columns', 'Date', 'How', 'Agreement with system', 'Students compared', 'Margin over next-best date'])
    for r in results:
        for b in r['blocks']:
            fit = b.get('fit', (0, 0))
            ws.append([r['cfg']['name'], ','.join(L(j) for j in b['cols']), b['date'] or '(none)', b.get('how') or '',
                       round(fit[0], 2), fit[1], round(b['margin'], 2) if 'margin' in b else ''])
            if b.get('how') == 'best fit' and (fit[0] < 0.8 or b.get('margin', 1) < 0.05):
                ws.cell(ws.max_row, 4).fill = fill('unknown mark')
    for col, w in zip('ABCDEFG', (16, 40, 40, 12, 22, 18, 22)): ws.column_dimensions[col].width = w

    for r in results:
        nm = r['cfg']['name'][:20]
        g = wb.create_sheet(f'{nm} grid'); g.freeze_panes = 'D2'
        g.append(['No', 'ID' if not codes else 'Code', 'Name'] + r['dates'] + ['Note  (a differing cell = your file | system)'])
        notes = {sid: f'only {where[5:]}' for sid, _, where in r['roster']}
        for c in g[1]: c.font = bold
        for n, (sid, (name, row)) in enumerate(r['grid'].items(), 1):
            a, b = who(sid, name)
            g.append([n, a, b] + [None] * len(r['dates']) + [notes.get(sid)])
            if sid in notes: g.cell(g.max_row, 4 + len(r['dates'])).fill = fill('roster')
            for k, d in enumerate(r['dates']):
                x, y, xr, yr, ok = row[d]
                c = g.cell(g.max_row, 4 + k)
                if r['cfg'].get('mine'):
                    kind = r['kinds'].get((sid, d))
                    if r['cfg']['system_format'] == 'roster': c.value = SHOW[x]
                    elif kind == 'system only' or (ok and x == 'N'): c.value = SHOW[y]
                    else: c.value = SHOW[x] if ok else f'{SHOW[x] or "–"} | {SHOW[y] or "–"}'
                    if kind: c.fill = fill(kind)
                else:
                    c.value = SHOW[y]
                    if not ok: c.fill = fill('system blank' if y == 'N' else 'sys')
                c.alignment = Alignment(horizontal='center')
        g.column_dimensions['B'].width = 12; g.column_dimensions['C'].width = 14
        for k in range(len(r['dates'])): g.column_dimensions[get_column_letter(4 + k)].width = 8

        s2 = wb.create_sheet(f'{nm} issues'); s2.freeze_panes = 'A2'
        s2.append(['ID' if not codes else 'Code', 'Name', 'Date', 'Your file', 'Your raw', 'System', 'System raw', 'Kind', 'Suggested fix', 'Done?'])
        for c in s2[1]: c.font = bold
        for sid, name, d, a, ar, b, br, kind, todo in r['issues']:
            x, y = who(sid, name)
            s2.append([x, y, d, a, ar, b, br, kind, todo, ''])
            s2.cell(s2.max_row, 8).fill = fill(kind if kind in FILL else 'sys')
        for sid, name, where in r['roster']:
            x, y = who(sid, name)
            s2.append([x, y, '', '', '', '', '', 'roster', f'Student {where}', '']); s2.cell(s2.max_row, 8).fill = fill('roster')
        s2.auto_filter.ref = s2.dimensions
        for col, w in zip('ABCDEFGHIJ', (12, 14, 8, 12, 9, 13, 11, 30, 60, 7)): s2.column_dimensions[col].width = w
    wb.save(path)

def main():
    folder = Path(sys.argv[1]).expanduser()
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    mode = sys.argv[sys.argv.index('--mode') + 1] if '--mode' in sys.argv else 'check'
    conf = json.load(open(folder / 'attendance_classes.json', encoding='utf-8'))
    if mode == 'update':
        return main_update(folder, conf, only)
    results = []
    for cls in conf['classes']:
        if only and cls['name'] != only: continue
        cls.setdefault('year', conf.get('year', 2026))
        results.append(compare(cls, folder))
    out = folder / '_attendance_check'; out.mkdir(exist_ok=True)
    anon = {}                                   # one code per student, the same in every class
    for r in results:
        for sid in r['grid']:
            anon.setdefault(sid, f'S{len(anon) + 1:03d}')
    write_book(results, out / 'attendance_check.xlsx')
    write_book(results, out / 'attendance_check_anon.xlsx', codes=anon)
    with open(out / 'anon_key.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['code', 'class', 'id', 'name'])
        for r in results:
            for sid, (nm, _) in r['grid'].items(): w.writerow([anon[sid], r['cfg']['name'], sid, nm])
    # screen output: codes only
    for r in results:
        c = r['cfg']; kinds = collections.Counter(i[7] for i in r['issues'])
        print(f"\n== {c['name']}: you {r['n_mine']} students, system {r['n_sys']}; {len(r['issues'])} issues; roster differences {len(r['roster'])}")
        for kd, n in kinds.most_common(): print(f'   {n:4}  {kd}')
        for b in r['blocks']:
            fit = b.get('fit', (0, 0))
            flag = '  <- check' if b.get('how') == 'best fit' and (fit[0] < 0.8 or b.get('margin', 1) < 0.05) else ''
            print(f"   cols {','.join(L(j) for j in b['cols']):10} -> {b['date'] or '(none)'} [{b.get('how')}] agree {fit[0]:.2f} on {fit[1]}"
                  + (f", margin {b['margin']:.2f}" if 'margin' in b else '') + flag)
            if flag and '--verbose' in sys.argv:
                print('      fit with each date:', {d: v for d, v in b['scores'].items() if v >= 0.5})
        for sid, nm, where in r['roster']: print(f'   roster: {anon[sid]} {where}')
    print(f'\nWrote {out}')
    rec = record_run('attendance_compare', near=folder, classes=len(results),
                     students=sum(len(r['grid']) for r in results), issues=sum(len(r['issues']) for r in results),
                     roster_differences=sum(len(r['roster']) for r in results))
    if rec:
        print(f'Run statistics added to {rec}')

def main_update(folder, conf, only):
    results = []
    for cls in conf['classes']:
        if only and cls['name'] != only: continue
        cls.setdefault('year', conf.get('year', 2026))
        results.append(update_absences(cls, folder))
    out = folder / '_attendance_check'; out.mkdir(exist_ok=True)
    anon = {}
    for r in results:
        for sid in r['rows']: anon.setdefault(sid, f'S{len(anon) + 1:03d}')
    write_update_book(results, out / 'attendance_update.xlsx')
    write_update_book(results, out / 'attendance_update_anon.xlsx', codes=anon)
    for r in results:
        k = collections.Counter(x[7] for x in r['changes'])
        cells = collections.Counter(col for _, out_ in r['rows'].values() for _, col, *_ in out_)
        print(f"== {r['cfg']['name']}: {len(r['rows'])} students, {len(r['dates'])} days x {r['hours']} hours; "
              f"blue (change the system) {k['blue']}, red (update your sheet) {k['red']}, "
              f"not taken {cells['grey']}, no mark anywhere {cells['yellow']}")
    print(f'\nWrote {out}')
    rec = record_run('attendance_compare_update', near=folder, classes=len(results),
                     students=sum(len(r['rows']) for r in results),
                     hours=sum(len(r['rows']) * len(r['dates']) * r['hours'] for r in results),
                     blue=sum(1 for r in results for x in r['changes'] if x[7] == 'blue'),
                     red=sum(1 for r in results for x in r['changes'] if x[7] == 'red'))
    if rec:
        print(f'Run statistics added to {rec}')
    return results

if __name__ == '__main__':
    main()
