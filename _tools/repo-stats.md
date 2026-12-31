---
title: "Team repo statistics"
title_ko: "팀 저장소 통계"
summary: "Turn a team's Git history into weekly charts: commits, lines changed, and work tagged as AI-assisted."
summary_ko: "팀의 Git 기록을 주별 그래프로 바꿉니다. 커밋, 변경된 줄, AI 활용 표시가 포함됩니다."
order: 380
visible: true
level: 3
group: repos
when: [end]
uses: [github]
status: ready
shot: repo-stats
shot_alt: "Three charts and a summary table made from a made-up team repository over eight weeks"
featured: true
file: repo_stats.py
limits:
  - "Commits and lines measure activity, not quality or effort."
  - "Pair work on one computer shows up as one person's commits."
needs: |
  Python 3, Git, and `pip install matplotlib`.
howto:
  - |
    Clone the team's repository (or use one you already have).
  - |
    Download `repo_stats.py` (button above) and run it on the repository:

    ```
    python repo_stats.py path/to/repo
    ```
  - |
    To mark an event on the charts, such as a design review, add `--event 2026-10-15 "Design review"`.
  - |
    Open the charts and the summary table, and give them to the team to write about.
ko:
  shot_alt: |-
    가상 팀 저장소의 8주간 기록으로 만든 그래프 세 개와 요약표
  needs: |
    Python 3, Git, 그리고 `pip install matplotlib`.
  howto:
    - |
      팀의 저장소를 복제하세요(이미 있으면 그것을 쓰세요).
    - |
      `repo_stats.py`를 내려받아(위 버튼) 저장소에 실행하세요.

      ```
      python repo_stats.py path/to/repo
      ```
    - |
      설계 검토 같은 일을 그래프에 표시하려면 `--event 2026-10-15 "Design review"`를 더하세요.
    - |
      그래프와 요약표를 열어 보고, 팀에게 주어 그에 대해 글을 쓰게 하세요.
  limits:
    - |
      커밋과 줄 수는 활동량이지 품질이나 노력이 아닙니다.
    - |
      컴퓨터 한 대로 짝 작업을 하면 한 사람의 커밋으로 나옵니다.
---
## Use it when
You teach a team project and want students to look at their own process, or write about it.

## What you get
- `commits.csv` and `weekly.csv`, with developers renamed Dev1, Dev2 and so on
- Charts of code changed per week, AI-tagged commits, and AI log entries by type of task
- A summary table ready for a report

## AI-tagged work
A commit counts as AI-assisted when its message says so, for example with a `Co-Authored-By` line or `[AI]`. Entries in `AI_LOG.md` count when they have a date. The tool reports what students wrote down. It cannot detect AI use that nobody recorded.

<!-- ko -->

## 이럴 때 쓰세요
팀 프로젝트를 가르치면서, 학생이 자기 팀의 과정을 살펴보거나 그에 대해 글을 쓰게 하고 싶을 때 씁니다.

## 결과물
- `commits.csv`와 `weekly.csv`. 개발자 이름은 Dev1, Dev2 등으로 바꿉니다.
- 주별 코드 변경량, AI 표시가 있는 커밋, 작업 종류별 AI 기록 그래프
- 보고서에 바로 넣을 수 있는 요약표

## AI 표시가 있는 작업
커밋 메시지에 `Co-Authored-By` 줄이나 `[AI]`처럼 AI를 썼다는 말이 있으면 AI의 도움을 받은 커밋으로 셉니다. `AI_LOG.md`의 기록은 날짜가 있으면 셉니다. 이 도구는 학생이 적은 것을 보고할 뿐, 아무도 기록하지 않은 AI 사용은 알아낼 수 없습니다.
