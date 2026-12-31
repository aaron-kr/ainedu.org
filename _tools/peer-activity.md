---
title: "Peer activity and pull request check"
title_ko: "팀 간 이슈·풀 리퀘스트 점검"
summary: "Finds the GitHub issues and pull requests each student opened on other teams' repositories and marks each separately (o / ~ / \\). Also the pull request checker: grade issues only, PRs only, both, or either."
summary_ko: "학생마다 다른 팀 저장소에 남긴 GitHub 이슈와 풀 리퀘스트를 찾아 각각 o / ~ / \\ 로 표시합니다. 풀 리퀘스트 점검기로도 씁니다: 이슈만, PR만, 둘 다, 둘 중 하나로 채점."
order: 330
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생 7명의 동료 활동. 다른 팀 저장소에 연 이슈와 풀 리퀘스트, 검토한 팀 수, o, ~, \ 표시가 있고, 팀 저장소가 없는 학생이 1명 있습니다.
  run_note: |-
    2026년 12월, 실제 대학원 소프트웨어공학 수업. 동료 검토 이슈는 대부분 한 번의 수업 시간에 썼고, 대부분의 학생은 정해진 수보다 적은 팀을 검토했습니다.
  run_labels:
    - "저장소"
    - "학생"
    - "완전한 동료 검토"
  needs: |
    Python 3, `pip install openpyxl`, 그리고 저장소에 접근할 수 있는 계정으로 로그인한 GitHub CLI(`gh`).
  howto_out: |
    `peer.xlsx`. 학생마다 한 줄(팀 저장소, 이슈 표시, PR 표시, `--count`에 따른 Peer mark, 개수), **Detail** 탭(모든 이슈와 PR의 저장소, 날짜, 설명 길이), **How marked** 탭이 있습니다. 화면에는 개수만 나옵니다.
  howto:
    - |
      `peer_activity.py`와 `teachers.py`를 한 폴더에 내려받으세요(위 버튼).
    - |
      학번과 깃허브 계정이 있는 명단 CSV를 만드세요(한 학생의 계정이 여러 개면 한 칸에 띄어쓰기로 구분).
    - |
      수업의 깃허브 조직(다른 곳에 있는 팀 저장소도 함께)에 실행하세요.

      ```
      python peer_activity.py --org your-class-org --like project-group --roster roster.csv --out peer.xlsx \
          --repo someone/team-repo-outside-the-org --issues 3 --prs 2 --pr-since 2026-12-01 --count both
      ```

      `--count`는 **Peer mark** 열 하나를 정합니다: `issues`(이슈만), `prs`(풀 리퀘스트만, PR 점검기로 쓸 때), `both`(두 표시 중 낮은 것, 기본값), `either`(높은 것).
  limits:
    - |
      이슈나 PR이 있고 설명이 있는지만 셉니다. 검토가 쓸모 있는지는 보지 않으니 몇 개를 읽어 보세요.
    - |
      팀원은 커밋으로 찾습니다(기본 5개 이상). git 밖에서 일한 학생은 팀 저장소가 없으며 Notes 열에 나옵니다.
    - |
      다른 팀 이슈에 단 댓글은 세지 않고, 학생이 직접 연 이슈와 PR만 셉니다.
    - |
      교사 계정(teachers.py)과 봇은 세지 않습니다.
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

The **Peer mark** follows `--count`:

- `issues`: the issue mark
- `prs`: the PR mark (a blank becomes `\`)
- `both`: the lower of the two
- `either`: the higher

Issues and PRs in a student's own team repository are counted separately: that is task tracking, not peer review. The marks file can go straight into the [final sheet](~/tools/final-sheet/) as a homework file.

<!-- ko -->

## 이럴 때 쓰세요

학생마다 다른 세 팀의 저장소에 GitHub 이슈를 열어 검토하고, 나중에 다른 프로젝트에 풀 리퀘스트를 두 번 보내게 했습니다. 증거가 저장소 스무 개에 흩어져 있고, 일부는 우리 조직 밖에 있습니다.

## 표시 방법

이슈와 풀 리퀘스트는 항상 따로 세고 따로 표시하므로, 하나만 채점하거나 둘 다 채점할 수 있습니다. 풀 리퀘스트 도구가 따로 있지 않습니다. 이 도구가 그 일도 합니다.

| 표시 | 이슈 | 풀 리퀘스트 |
|---|---|---|
| `o` | 다른 팀 저장소에 이슈 `--issues`(3)개 이상 | `--pr-since` 이후 다른 저장소 `--prs`(2)곳 이상에 PR, 각각 설명 있음 |
| `~` | 하나 이상 | 그 날짜 이후의 PR 아무거나(빈 "test" PR 포함) |
| `\` / 빈칸 | 없음(`\`) | 없음(빈칸: PR은 보너스인 경우가 많음) |

**Peer mark**는 `--count`에 따라 정해집니다.

- `issues`: 이슈 표시
- `prs`: PR 표시(빈칸은 `\`가 됨)
- `both`: 둘 중 낮은 것
- `either`: 둘 중 높은 것

자기 팀 저장소의 이슈와 PR은 따로 셉니다. 동료 검토가 아니라 할 일 관리이기 때문입니다. 결과 파일은 과제 파일로 [최종 성적 시트](~/tools/final-sheet/)에 바로 넣을 수 있습니다.
