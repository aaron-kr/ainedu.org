---
title: "Team repo statistics"
title_ko: "팀 저장소 통계"
summary: "Turn a team's Git history into weekly charts: commits, lines changed, and work tagged as AI-assisted."
summary_ko: "팀의 Git 기록을 주별 그래프로 바꿉니다. 커밋, 변경된 줄, AI 활용 표시가 포함됩니다."
order: 10.8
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
---
## Use it when
You teach a team project and want students to look at their own process, or write about it.

## What you get
- `commits.csv` and `weekly.csv`, with developers renamed Dev1, Dev2 and so on
- Charts of code changed per week, AI-tagged commits, and AI log entries by type of task
- A summary table ready for a report

## AI-tagged work
A commit counts as AI-assisted when its message says so, for example with a `Co-Authored-By` line or `[AI]`. Entries in `AI_LOG.md` count when they have a date. The tool reports what students wrote down. It cannot detect AI use that nobody recorded.
