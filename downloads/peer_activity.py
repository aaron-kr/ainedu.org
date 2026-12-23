"""Peer activity across team repos: who opened issues and pull requests on OTHER teams' repos -> o / ~ / \\ marks.

This is also the pull request checker: issues and PRs are counted and marked separately (two columns), and
--count picks which of them the single "Peer mark" column uses (issues only, PRs only, both needed, or either).

For team-project classes where each student reviews other teams (a GitHub issue per team) and sends pull
requests to other repos. Reads everything through the GitHub CLI (`gh auth login` once), so it also sees
repos outside your classroom organization.

    python peer_activity.py --org my-class-org --like "project-group" --roster roster.csv --out peer.xlsx
        [--repo owner/extra-repo ...] [--issues 3] [--prs 2] [--pr-since 2026-12-01] [--min-commits 5]
        [--count both|issues|prs|either]

roster.csv: student ID and GitHub account (several accounts in one cell, separated by spaces, are merged).
Team members are found from each repo's contributors: an account with at least --min-commits commits belongs
to that team (a few commits from a merged pull request do not make someone a member).

Marks per student:
  issues: o = at least --issues issues on other teams' repos, ~ = at least one, \\ = none
  PRs:    o = pull requests to at least --prs different other repos (since --pr-since, with a description),
          ~ = any PR since then (also empty "test" PRs), blank = none (PRs are often a bonus)
  Peer mark (--count): issues = the issues mark only; prs = the PR mark only (blank PR counts as \\ here);
          both (default) = the lower of the two; either = the higher of the two
Issues and PRs in a student's own team repo are counted separately (task tracking, not peer review).
Your own accounts (tools/teachers.py) and bots are never counted.

Privacy: the workbook has student IDs and accounts; keep it private. The console prints counts only.
"""
import argparse, csv, json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try: from teachers import is_teacher
except ImportError:
    def is_teacher(n): return False


def gh(*args):
    r = subprocess.run(['gh', *args], capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        return None
    return json.loads(r.stdout or 'null')


def read_roster(p):
    rows = [[c.strip() for c in r] for r in csv.reader(open(p, encoding='utf-8-sig'))]
    head = [h.lower() for h in rows[0]] if rows else []
    ci = next((i for i, h in enumerate(head) if h in ('id', 'student id', 'student_id', '학번')), 0)
    cg = next((i for i, h in enumerate(head) if 'github' in h or h in ('account', 'login')), 1)
    out = {}
    for r in rows[1:]:
        if len(r) > max(ci, cg):
            for acc in re.split(r'[\s,/;]+', r[cg]):
                if acc and '@' not in acc: out[acc.lower()] = r[ci]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--org'); ap.add_argument('--like', default='', help='repo name must contain this')
    ap.add_argument('--repo', action='append', default=[], help='extra repos owner/name (repeatable)')
    ap.add_argument('--roster', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--issues', type=int, default=3); ap.add_argument('--prs', type=int, default=2)
    ap.add_argument('--pr-since', default=''); ap.add_argument('--min-commits', type=int, default=5)
    ap.add_argument('--count', choices=['both', 'issues', 'prs', 'either'], default='both',
                    help='what the Peer mark column uses: issues only, PRs only, both needed (default), or either one')
    a = ap.parse_args()

    repos = list(a.repo)
    if a.org:
        js = gh('repo', 'list', a.org, '--limit', '500', '--json', 'name') or []
        repos += [f"{a.org}/{x['name']}" for x in js if a.like in x['name']]
    roster = read_roster(a.roster)
    sid = lambda login: roster.get((login or '').lower())
    skip = lambda login: not login or is_teacher(login) or 'bot' in login.lower()

    team = {}
    for r in repos:
        cs = gh('api', f'repos/{r}/contributors?per_page=100') or []
        team[r] = {sid(c['login']) for c in cs if isinstance(c, dict) and c.get('contributions', 0) >= a.min_commits and sid(c.get('login'))}
    iss, prs, own_i, own_p = defaultdict(list), defaultdict(list), defaultdict(int), defaultdict(int)
    for r in repos:
        for kind, store, own, fields in (('issue', iss, own_i, 'number,author,createdAt,body'),
                                         ('pr', prs, own_p, 'number,author,createdAt,body')):
            for it in gh(kind, 'list', '-R', r, '--state', 'all', '--limit', '1000', '--json', fields) or []:
                login = (it.get('author') or {}).get('login', '')
                if skip(login): continue
                s = sid(login)
                if not s: continue
                if s in team[r]: own[s] += 1; continue
                store[s].append((r.split('/')[-1], it['createdAt'][:10], len(it.get('body') or '')))

    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Peer activity'
    ws.append(['ID', 'GitHub', 'Team repo(s)', f'Issue mark ({a.issues}+)', 'Issues on other teams', 'Teams reviewed',
               f'PR mark ({a.prs}+ repos)', 'PRs to other repos', f'Peer mark ({a.count})', 'Own-repo issues', 'Own-repo PRs', 'Notes'])
    rank = {'\\': 0, '': 0, '~': 1, 'o': 2}
    def peer(im, pm):
        pm = pm or '\\'
        if a.count == 'issues': return im
        if a.count == 'prs': return pm
        return (min if a.count == 'both' else max)((im, pm), key=lambda m: rank[m])
    ids = sorted(set(roster.values()))
    accs = defaultdict(list)
    for g, i in roster.items(): accs[i].append(g)
    cnt = defaultdict(int)
    for i in ids:
        mine = [r.split('/')[-1] for r, t in team.items() if i in t]
        ni = len(iss[i]); im = 'o' if ni >= a.issues else '~' if ni else '\\'
        p_all = [p for p in prs[i] if p[1] >= a.pr_since]
        p_real = {p[0] for p in p_all if p[2] > 50}
        pm = 'o' if len(p_real) >= a.prs else '~' if p_all else ''
        notes = [] if mine else ['no team repo with enough commits']
        mk = peer(im, pm)
        cnt['issues ' + im] += 1; cnt['prs ' + (pm or '-')] += 1; cnt[f'peer({a.count}) ' + mk] += 1
        ws.append([i, ' / '.join(accs[i]), ', '.join(mine), im, ni, len({x[0] for x in iss[i]}), pm,
                   len(p_all), mk, own_i[i], own_p[i], '; '.join(notes)])
    red = PatternFill('solid', fgColor='FFC7CE'); amb = PatternFill('solid', fgColor='FFEB9C')
    for row in ws.iter_rows(min_row=2):
        for c in (row[3], row[6], row[8]):
            c.alignment = Alignment(horizontal='center')
            if c.value == '\\': c.fill = red
            elif c.value == '~': c.fill = amb
    for c in ws[1]: c.font = Font(bold=True)
    ws2 = wb.create_sheet('Detail')
    ws2.append(['ID', 'kind', 'repo', 'date', 'description length'])
    for i in ids:
        for x in iss[i]: ws2.append([i, 'issue', *x])
        for x in prs[i]: ws2.append([i, 'PR', *x])
    ws3 = wb.create_sheet('How marked')
    for line in __doc__.strip().split('\n'): ws3.append([line])
    wb.save(a.out)
    print(f'{len(repos)} repos, {len(ids)} students; ' + ', '.join(f'{k}: {v}' for k, v in sorted(cnt.items())) + f' -> {a.out}')


if __name__ == '__main__':
    main()
