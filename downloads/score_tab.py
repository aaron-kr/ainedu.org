"""Score tab: per-student scores for individual work (papers, talks, reviews) as one tab in the FINAL workbook.

    python score_tab.py FINAL_attendance_X.xlsx scores.csv --tab Research
        --parts "Lit review v1:lr1:100:20, Lit review v2:lr2:100:20, Final paper:paper:100:40, Talk:talk:20:20"
        [--refresh]

scores.csv: one row per student: "id" (student number), optional "account", one column per part, and
optionally "<column>_note" (why that score) and "flag" (something to check, e.g. "ASK: final paper").
--parts  "Label:column:full marks:weight", comma separated. The weights are cells in the tab, so you can
         change them later; the Project score = sum of (part / full marks x weight) / sum of weights x 100.

The tab: row 1 explains, row 2 the weights, row 3 full marks, row 4 headers, students from row 5:
    A ID · B Name · C Account · D Check (the flag) · E parts given · F parts missing · G Project score ·
    then one column per part and one note column per part.
A blank part counts as 0 and is shown red, like a flagged student, so nothing missing goes unseen.
The FINAL tab's Proj column looks column G up by student number (the same lookup final_sheet.py writes when
the class has "project": {"tab": "<name>"} in attendance_classes.json); the Proj weight is in Settings.
Running again keeps what you typed in the tab (scores, notes, weights) and only adds students and fills
blanks from the CSV; --refresh takes every score and note from the CSV again. The FINAL file is backed up
to ~/ainedu-private/out/backups first. The screen shows counts only.
"""
import argparse, csv, datetime, shutil, sys
from pathlib import Path


def parse_parts(t):
    out = []
    for p in t.split(','):
        lab, col, mx, w = [x.strip() for x in p.split(':')]
        out.append((lab, col, float(mx), float(w)))
    return out


def num(v):
    try: return float(v) if str(v).strip() != '' else None
    except ValueError: return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('final'); ap.add_argument('scores'); ap.add_argument('--tab', default='Research')
    ap.add_argument('--parts', required=True); ap.add_argument('--refresh', action='store_true')
    a = ap.parse_args()
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.utils import get_column_letter as CL
    final = Path(a.final); parts = parse_parts(a.parts); n = len(parts)
    rows = {str(r['id']).strip(): r for r in csv.DictReader(open(a.scores, encoding='utf-8-sig')) if str(r.get('id', '')).strip()}
    bk = Path.home() / 'ainedu-private' / 'out' / 'backups'; bk.mkdir(parents=True, exist_ok=True)
    bkf = bk / f"{final.stem}.{datetime.datetime.now():%Y%m%d-%H%M%S}{final.suffix}"; shutil.copy2(final, bkf)
    wb = openpyxl.load_workbook(final); fin = wb['FINAL']
    lab = {j: str(fin.cell(4, j).value or '') for j in range(1, fin.max_column + 1)}
    name_c = next((j for j, l in lab.items() if l == 'Name'), 3)
    students = []
    for r in range(7, fin.max_row + 1):
        sid = str(fin.cell(r, 2).value or '').strip()
        if not sid: break
        students.append((r, sid, fin.cell(r, name_c).value))

    old, old_w = {}, {}
    if a.tab in wb.sheetnames:                     # what you typed last time
        ws = wb[a.tab]
        heads = {str(ws.cell(4, j).value or ''): j for j in range(1, ws.max_column + 1)}
        for lab_, *_ in parts:
            if lab_ in heads and isinstance(ws.cell(2, heads[lab_]).value, (int, float)): old_w[lab_] = ws.cell(2, heads[lab_]).value
        for r in range(5, ws.max_row + 1):
            sid = str(ws.cell(r, 1).value or '').strip()
            if sid: old[sid] = {h: ws.cell(r, j).value for h, j in heads.items() if h}
        idx = wb.sheetnames.index(a.tab); del wb[a.tab]
    else:
        idx = 1
    ws = wb.create_sheet(a.tab, idx)
    bold = Font(bold=True); head = PatternFill('solid', fgColor='EDE9FE'); yel = PatternFill('solid', fgColor='FEF9C3')
    ws['A1'] = (f'{a.tab}: one row per student · Project score = sum of (part / full marks x weight) / sum of weights x 100 · '
                'change any score, note or weight (row 2) and the FINAL tab follows · red = missing (counts as 0) or something to check')
    ws['A1'].font = bold
    c0 = 8                                          # first part column (H)
    ws.cell(2, c0 - 1, 'weight').font = bold; ws.cell(3, c0 - 1, 'full marks').font = bold
    hdr = ['ID', 'Name', 'Account', 'Check', 'Parts given', 'Parts missing', 'Project score'] + [p[0] for p in parts] + [f'{p[0]} note' for p in parts]
    for j, h in enumerate(hdr, 1): c = ws.cell(4, j, h); c.font = bold; c.fill = head; c.alignment = Alignment(wrap_text=True, vertical='top')
    for i, (lab_, col, mx, w) in enumerate(parts):
        ws.cell(2, c0 + i, old_w.get(lab_, w)).fill = yel; ws.cell(3, c0 + i, mx)
    W = f'${CL(c0)}$2:${CL(c0 + n - 1)}$2'; MX = f'${CL(c0)}$3:${CL(c0 + n - 1)}$3'
    flagged = missing = 0
    for k, (fr, sid, nm) in enumerate(students):
        r = 5 + k; src = rows.get(sid, {}); o = old.get(sid, {}) if not a.refresh else {}
        ws.cell(r, 1, sid); ws.cell(r, 2, nm); ws.cell(r, 3, o.get('Account') or src.get('account') or None)
        flag = o.get('Check') if o.get('Check') not in (None, '') else (src.get('flag') or None)
        ws.cell(r, 4, flag); flagged += bool(flag)
        for i, (lab_, col, mx, w) in enumerate(parts):
            v = o.get(lab_)
            v = v if isinstance(v, (int, float)) else num(src.get(col))
            ws.cell(r, c0 + i, v).alignment = Alignment(horizontal='center')
            nt = o.get(f'{lab_} note') or src.get(f'{col}_note') or None
            ws.cell(r, c0 + n + i, nt)
            if v in (None, 0): missing += 1
        rng = f'{CL(c0)}{r}:{CL(c0 + n - 1)}{r}'
        ws.cell(r, 5, f'=COUNTIF({rng},">0")')
        ws.cell(r, 6, f'={n}-E{r}')
        ws.cell(r, 7, f'=ROUND(SUMPRODUCT({rng}/{MX}*{W})/SUM({W})*100,1)')
        ws.cell(r, 7).font = bold
    last = 4 + len(students)
    red = PatternFill('solid', fgColor='FCA5A5')
    if students:
        ws.conditional_formatting.add(f'{CL(c0)}5:{CL(c0 + n - 1)}{last}', FormulaRule(formula=[f'N({CL(c0)}5)=0'], fill=red))
        ws.conditional_formatting.add(f'D5:D{last}', FormulaRule(formula=['D5<>""'], fill=red))
        ws.conditional_formatting.add(f'F5:F{last}', FormulaRule(formula=['F5>0'], fill=red))
        for lo, hi, rgb in ((90, 101, 'BBF7D0'), (80, 90, 'FEF08A'), (0, 80, 'FDBA74')):
            ws.conditional_formatting.add(f'G5:G{last}', FormulaRule(formula=[f'AND(ISNUMBER(G5),G5>={lo},G5<{hi})'], fill=PatternFill('solid', fgColor=rgb)))
    for j, wdt in zip(range(1, c0), (11, 14, 16, 22, 7, 7, 9)): ws.column_dimensions[CL(j)].width = wdt
    for i in range(n): ws.column_dimensions[CL(c0 + i)].width = 9; ws.column_dimensions[CL(c0 + n + i)].width = 48
    ws.row_dimensions[4].height = 30; ws.freeze_panes = 'D5'
    # FINAL: Proj points from column G, by student number
    proj = max((j for j, l in lab.items() if l == 'Proj'), default=None)
    if proj:
        for fr, sid, nm in students:
            look = f"INDEX('{a.tab}'!$G:$G,MATCH($B{fr},'{a.tab}'!$A:$A,0))"
            fin.cell(fr, proj, f'=IFERROR(IF(ISNUMBER({look}),{look},""),"")')
    wb.save(final)
    print(f'{a.tab} tab: {len(students)} students, {sum(1 for s in students if s[1] in rows)} in the CSV, '
          f'{missing} missing parts, {flagged} flagged; FINAL Proj linked: {bool(proj)}; backup in {bk}')


if __name__ == '__main__':
    main()
