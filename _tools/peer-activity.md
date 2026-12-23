---
title: "Peer activity and pull request check"
title_ko: "팀 간 이슈·풀 리퀘스트 점검"
summary: "Finds the GitHub issues and pull requests each student opened on other teams' repositories and marks each separately (o / ~ / \\). Also the pull request checker: grade issues only, PRs only, both, or either."
summary_ko: "학생마다 다른 팀 저장소에 남긴 GitHub 이슈와 풀 리퀘스트를 찾아 각각 o / ~ / \\ 로 표시합니다. 풀 리퀘스트 점검기로도 씁니다: 이슈만, PR만, 둘 다, 둘 중 하나로 채점."
order: 10.6
group: repos
when: [final]
uses: [github]
shot: peer-activity
shot_alt: "Peer activity for seven made-up students: issues and pull requests opened on other teams' repos, teams reviewed, o, ~ and \\ marks, and one student with no team repo."
shot_kind: illustration
status: ready
file: peer_activity.py
run_stats:
  - { n: "22", label: "repos" }
  - { n: "24", label: "students" }
  - { n: "7", label: "full peer reviews" }
run_note: "One real graduate software-engineering class, December 2026. Most peer-review issues were written in one class session; most students reviewed fewer teams than assigned."
needs: |
  Python 3, `pip install openpyxl`, and the GitHub CLI (`gh`) signed in with access to the repositories.
howto:
  - |
    Download `peer_activity.py` and `teachers.py` (buttons above) into one folder.
  - |
    Make a roster CSV with the student number and the GitHub account (several accounts for one student in one cell, separated by spaces).
  - |
    Run it on your classroom organization (and any team repos that live elsewhere):

    ```
    python peer_activity.py --org your-class-org --like project-group --roster roster.csv --out peer.xlsx \
        --repo someone/team-repo-outside-the-org --issues 3 --prs 2 --pr-since 2026-12-01 --count both
    ```

    `--count` decides the single **Peer mark** column: `issues` (issues only), `prs` (pull requests only: use this as a PR checker), `both` (the lower of the two marks, the default) or `either` (the higher).
howto_out: |
  `peer.xlsx` with one row per student (team repo, issue mark, PR mark, the Peer mark for your `--count` choice, counts), a **Detail** tab (every issue and PR: repo, date, description length) and a **How marked** tab. The screen shows counts only.
limits:
  - "It counts that an issue or a PR exists and has a description, not whether the review is useful. Read a few."
  - "Team members are found from commits (5 or more by default). A student who worked outside git has no team repo; the Notes column says so."
  - "Comments on other teams' issues are not counted, only issues and PRs a student opened."
  - "Your own accounts (teachers.py) and bots are never counted."
---
## Use it when

Each student was asked to review three other teams by opening a GitHub issue on their repository, and later to send two pull requests to other projects. The evidence is spread over twenty repositories, some outside your organization.

## How it marks

Issues and pull requests are always counted and marked separately, so you can grade one, the other, or both. There is no separate pull request tool: this is it.

| Mark | Issues | Pull requests |
|---|---|---|
| `o` | at least `--issues` (3) issues on other teams' repos | PRs to at least `--prs` (2) different other repos since `--pr-since`, each with a description |
| `~` | at least one | any PR since that date (also empty "test" PRs) |
| `\` / blank | none (`\`) | none (blank: PRs are often a bonus) |

| Peer mark | `--count issues`: the issue mark · `--count prs`: the PR mark (blank becomes `\`) · `--count both`: the lower of the two · `--count either`: the higher | |

Issues and PRs in a student's own team repository are counted separately: that is task tracking, not peer review. The marks file can go straight into the [final sheet](~/tools/final-sheet/) as a homework file.
