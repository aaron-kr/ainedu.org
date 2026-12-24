"""GitHub Discussions homework check: one weekly reflection + replies to classmates -> o / ~ / \\ marks.

For classes where every week is one Discussion thread: each student posts one reflection (a top-level
comment) and replies under 2-3 classmates' reflections. This reads every thread through the GitHub CLI
(`gh auth login` once; nothing else to install) and writes a workbook with one mark per student per week.

    python discussions_check.py --repo OWNER/REPO --roster roster.csv --out discussions.xlsx
        [--category "Weekly Readings"] [--min-replies 2] [--min-parts 3] [--optional "Week 1"] [--json saved.json]
        [--reply-bonus "1:1,4:2" --bonus-csv reply_bonus.csv]

roster.csv: two columns, student ID and GitHub account (a header row is fine; extra columns are ignored).
A workbook works too (first sheet, the same two columns, or columns named "ID" and "GitHub").
Accounts not in the roster still get a row, marked "not on roster", so you can match them by hand.

The mark for one week (same symbols as the other homework tools):
  o   a reflection with at least --min-parts of its 4 parts (default 3) AND at least --min-replies replies to
      classmates (default 2). "--min-replies 0 --min-parts 0" = posting the reflection is the whole requirement.
  ~   something was posted, but the reflection is thin or missing parts, or there are too few replies
      (or only replies, no reflection)
  \\   nothing posted in that thread
Parts of a reflection (the weekly reflection template): a citation (IEEE line, DOI or link), a summary,
"something I didn't know", and "a question or note for future research". The "AI-assisted:" line is
counted separately (a column of its own), and never changes the mark.
Replies to yourself and replies by teacher accounts (tools/teachers.py) are not counted. Threads whose
title matches --optional are shown but are never marked \\ (an empty optional week is left blank).
Late posts are listed in the Notes column (date only) but cost nothing.

Replies as a bonus (--reply-bonus "WEEKS:POINTS,..."): "1:1,4:2" gives 1 point to a student who replied to a
classmate in at least 1 week and 2 points from 4 weeks. The points are in a Bonus column and, with --bonus-csv,
in a CSV (id, points, note) that final_sheet.py adds to the total out of 100 ("extra" in the class settings).

Privacy: the workbook holds student IDs and accounts. Keep it in your private folder. The console shows
only counts. Post text is never printed; the "Words" columns give lengths only.
"""
import argparse, csv, json, re, subprocess, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try: from teachers import is_teacher
except ImportError:
    def is_teacher(n): return False

Q = '''query($owner:String!,$name:String!,$after:String){repository(owner:$owner,name:$name){
 discussions(first:20,after:$after){pageInfo{hasNextPage endCursor} nodes{number title createdAt category{name}
  comments(first:100){nodes{author{login} createdAt body replies(first:100){nodes{author{login} createdAt body}}}}}}}}'''

PARTS = {
    'citation': r'\[\d+\]|doi\.org|doi:|https?://|et al\.|\bvol\.|proc\.|arxiv',
    'summary': r'summary|this (paper|study|article) (is about|proposes|presents|investigates|examines|explores)',
    'new': r"didn'?t know|did not know|new to me|learn(ed|t)|surpris|interesting",
    'question': r'question|future research|limitation|i wonder|could be extended|open problem|future work',
}


def fetch(repo):
    owner, name = repo.split('/', 1)
    out, after = [], None
    while True:
        args = ['gh', 'api', 'graphql', '-f', f'query={Q}', '-F', f'owner={owner}', '-F', f'name={name}']
        if after: args += ['-F', f'after={after}']
        r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8')
        if r.returncode:
            sys.exit('gh failed: ' + r.stderr.strip()[:300])
        d = json.loads(r.stdout)['data']['repository']['discussions']
        out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        after = d['pageInfo']['endCursor']


def read_roster(p):
    p = Path(p); rows = []
    if p.suffix.lower() in ('.xlsx', '.xlsm'):
        import openpyxl
        ws = openpyxl.load_workbook(p, data_only=True).worksheets[0]
        rows = [[str(c or '').strip() for c in r] for r in ws.iter_rows(values_only=True)]
    else:
        rows = [[c.strip() for c in r] for r in csv.reader(open(p, encoding='utf-8-sig'))]
    if not rows: return {}
    head = [h.lower() for h in rows[0]]
    ci = next((i for i, h in enumerate(head) if h in ('id', 'student id', 'student_id', '학번')), 0)
    cg = next((i for i, h in enumerate(head) if 'github' in h or h in ('account', 'login')), 1)
    gh = {}
    for r in rows[(1 if not re.fullmatch(r'\d{6,}', rows[0][ci] if len(rows[0]) > ci else '') else 0):]:
        if len(r) <= max(ci, cg) or not r[cg]: continue
        for acc in re.split(r'[\s,/;]+', r[cg]):
            if acc and '@' not in acc: gh[acc.lower()] = r[ci]
    return gh


def window_end(title):
    """'Week 2 Reading Responses - 9.10-9.17' -> month 9 day 17 (year from the post dates)."""
    m = re.findall(r'(\d{1,2})[./-](\d{1,2})', title)
    return (int(m[-1][0]), int(m[-1][1])) if m else None


def judge(body):
    low = body.lower()
    parts = [k for k, pat in PARTS.items() if re.search(pat, low)]
    ai = bool(re.search(r'ai[- ]assist|ai use|used (chatgpt|claude|gemini|copilot|ai)|ai:\s', low))
    return parts, ai, len(re.findall(r"[A-Za-z가-힣][\w'-]*", body))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', required=True); ap.add_argument('--roster'); ap.add_argument('--out', required=True)
    ap.add_argument('--category', default=''); ap.add_argument('--min-replies', type=int, default=2)
    ap.add_argument('--min-parts', type=int, default=3)
    ap.add_argument('--reply-bonus', default='', help='"WEEKS:POINTS,..." e.g. "1:1,4:2"')
    ap.add_argument('--bonus-csv', help='write id,points,note for final_sheet.py "extra"')
    ap.add_argument('--optional', default=r'^Week 1\b'); ap.add_argument('--json', help='use a saved gh JSON instead of fetching')
    ap.add_argument('--skip', default=r'welcome|announcement', help='thread titles to leave out (regex)')
    a = ap.parse_args()

    threads = json.loads(Path(a.json).read_text('utf-8'))['data']['repository']['discussions']['nodes'] if a.json else fetch(a.repo)
    threads = [t for t in threads if (not a.category or (t.get('category') or {}).get('name', '') == a.category) and not re.search(a.skip, t['title'], re.I)]
    threads.sort(key=lambda t: t['createdAt'])
    roster = read_roster(a.roster) if a.roster else {}

    cell = defaultdict(dict)       # login -> thread no -> info
    for t in threads:
        end = window_end(t['title']); year = int(t['createdAt'][:4])
        for c in t['comments']['nodes']:
            who = ((c.get('author') or {}).get('login') or '').lower()
            if who and not is_teacher(who):
                parts, ai, w = judge(c['body'])
                info = cell[who].setdefault(t['number'], dict(posts=0, parts=0, ai=False, words=0, replies=0, late=[]))
                info['posts'] += 1; info['words'] += w; info['ai'] |= ai
                info['parts'] = max(info['parts'], len(parts))
                if end and c['createdAt'][:10] > f'{year}-{end[0]:02d}-{end[1]:02d}': info['late'].append(c['createdAt'][5:10])
            for rp in c['replies']['nodes']:
                rw = ((rp.get('author') or {}).get('login') or '').lower()
                if not rw or rw == who or is_teacher(rw): continue
                info = cell[rw].setdefault(t['number'], dict(posts=0, parts=0, ai=False, words=0, replies=0, late=[]))
                info['replies'] += 1

    def mark(i, optional):
        if not i or (i['posts'] == 0 and i['replies'] == 0): return '' if optional else '\\'
        if i['posts'] and i['parts'] >= a.min_parts and i['replies'] >= a.min_replies: return 'o'
        return '~'

    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Discussions'
    opt = [bool(re.search(a.optional, t['title'], re.I)) for t in threads]
    head = ['ID', 'GitHub'] + [re.sub(r'\s*Reading Responses', '', t['title'])[:28] + (' (optional)' if o else '') for t, o in zip(threads, opt)] + ['o', '~', '\\', 'AI line', 'Replies', 'Reply weeks', 'Bonus', 'Words', 'Notes']
    ws.append(head)
    people = defaultdict(list)            # one row per student: several accounts are merged
    for g in sorted(set(cell) | set(roster)):
        people[roster.get(g) or 'not on roster: ' + g].append(g)
    counts = defaultdict(int)
    tiers = sorted((int(w), float(p)) for w, p in (x.split(':') for x in a.reply_bonus.split(',') if ':' in x))
    bonus_rows = []
    for key in sorted(people, key=lambda k: (k.startswith('not on'), k)):
        accs = people[key]
        merged = {}
        for g in accs:
            for no, i in cell[g].items():
                m0 = merged.setdefault(no, dict(posts=0, parts=0, ai=False, words=0, replies=0, late=[]))
                for k in ('posts', 'words', 'replies'): m0[k] += i[k]
                m0['parts'] = max(m0['parts'], i['parts']); m0['ai'] |= i['ai']; m0['late'] += i['late']
        row = [key if not key.startswith('not on') else 'not on roster', ' / '.join(accs)]; ai = reps = words = rweeks = 0; notes = []
        for t, o in zip(threads, opt):
            i = merged.get(t['number']); m = mark(i, o); row.append(m); counts[m] += 1
            if i:
                ai += i['ai']; reps += i['replies']; words += i['words']; rweeks += i['replies'] > 0
                if i['late']: notes.append(f"#{t['number']} late {i['late'][0]}")
                if i['posts'] > 1: notes.append(f"#{t['number']} {i['posts']} posts")
        bonus = max([p for w, p in tiers if rweeks >= w], default=0)
        if bonus and not key.startswith('not on'): bonus_rows.append((key, bonus, f'replies to classmates in {rweeks} week(s)'))
        row += [row[2:2 + len(threads)].count('o'), row[2:2 + len(threads)].count('~'), row[2:2 + len(threads)].count('\\'), ai, reps, rweeks, bonus or None, words, '; '.join(notes)]
        ws.append(row)
    for c in ws[1]: c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical='top')
    red = PatternFill('solid', fgColor='FFC7CE'); amb = PatternFill('solid', fgColor='FFEB9C')
    for r in ws.iter_rows(min_row=2, min_col=3, max_col=2 + len(threads)):
        for c in r:
            c.alignment = Alignment(horizontal='center')
            if c.value == '\\': c.fill = red
            elif c.value == '~': c.fill = amb
    ws.freeze_panes = 'C2'; ws.column_dimensions['B'].width = 24
    ws2 = wb.create_sheet('How marked')
    for line in __doc__.strip().split('\n'): ws2.append([line])
    ws2.append([]); ws2.append([f'Threads: {len(threads)} · minimum replies: {a.min_replies} · minimum parts: {a.min_parts} · reply bonus: {a.reply_bonus or "none"} · run {datetime.now():%Y-%m-%d %H:%M}'])
    wb.save(a.out)
    if a.bonus_csv:
        with open(a.bonus_csv, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f); w.writerow(['id', 'points', 'note']); w.writerows(bonus_rows)
    off = sum(1 for k in people if k.startswith('not on')) if roster else 0
    print(f'{len(threads)} threads, {len(people)} students ({off} not on the roster); marks o={counts["o"]} ~={counts["~"]} \\={counts["\\"]} -> {a.out}')
    if tiers: print(f'reply bonus: {len(bonus_rows)} students, ' + ', '.join(f'{p:g} pt: {sum(1 for _, b, _ in bonus_rows if b == p)}' for _, p in tiers))


if __name__ == '__main__':
    main()
