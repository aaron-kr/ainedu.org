---
title: "Discussions check"
title_ko: "GitHub 토론 과제 점검"
summary: "Marks weekly GitHub Discussions homework for each student: a reflection with the parts you ask for, and replies to classmates. One mark per week, in the same o / ~ / \\ form the final sheet reads."
summary_ko: "GitHub Discussions 주간 과제를 학생별로 점검합니다: 요구한 요소를 갖춘 성찰 글과 동료 댓글. 주마다 최종 성적 시트가 읽는 o / ~ / \\ 표시 하나를 줍니다."
order: 10.7
group: repos
when: [weekly, final]
uses: [github]
shot: discussions-check
shot_alt: "Discussions marks for seven made-up students over six weeks (week 1 optional), with o, ~ and \\ per week, replies, reply weeks and a 1 or 2 point bonus."
shot_kind: illustration
status: ready
file: discussions_check.py
run_stats:
  - { n: "8", label: "weekly threads" }
  - { n: "24", label: "students" }
  - { n: "115", label: "reflections" }
run_note: "One real research-methods class, December 2026. Most reflections had the parts; most missing marks were missing replies, not missing posts."
needs: |
  Python 3, `pip install openpyxl`, and the GitHub CLI (`gh`) signed in with access to the repository.
howto:
  - |
    Download `discussions_check.py` and `teachers.py` (buttons above) into one folder.
  - |
    Make a roster CSV (or xlsx) with the student number and the GitHub account; several accounts for one student go in one cell, separated by spaces.
  - |
    Run it:

    ```
    python discussions_check.py --repo your-org/your-course --roster roster.csv --out discussions.xlsx
    ```

    Options: `--category "Weekly reflections"` (only one category), `--min-replies 1` (default 2), `--min-parts 0` (default 3: any reflection counts), `--optional '^Week 1\b'` (a bonus week: blank instead of `\`), `--skip 'welcome|announcement'`, `--json saved.json` (read a saved download instead of GitHub), `--reply-bonus "1:1,4:2" --bonus-csv reply_bonus.csv` (replies as bonus points, below).
howto_out: |
  `discussions.xlsx` with a **Discussions** tab (one row per student, one column per weekly thread, notes) and a **How marked** tab. The screen shows counts only.
limits:
  - "It checks that the parts are there, not that they are good. Read a few before you trust the marks."
  - "The parts are found by words and patterns (a DOI or link, \"I didn't know\", a question mark). A reflection written very differently can miss a part; change the mark by hand."
  - "Only threads in the repository are read. Work posted elsewhere is not seen."
  - "Your own accounts (teachers.py) are never counted."
---
## Use it when

Each week, students post a reflection in the course repository's Discussions and reply to two classmates. At the end of term you need one mark per week per student, and clicking through eight threads of thirty posts is slow.

## How it marks

Each top-level thread is one week. For each student:

| Mark | When |
|---|---|
| `o` | a reflection with at least 3 of the 4 parts (a citation, a summary, something new to them, a question) **and** at least `--min-replies` replies (default 2) to classmates' posts in that thread |
| `~` | they posted something (a thin reflection, or replies without enough) |
| `\` | nothing in that thread (a blank for an `--optional` week) |

**Posting as the whole requirement, replies as a bonus.** With `--min-replies 0 --min-parts 0`, a posted reflection is `o`. Add `--reply-bonus "1:1,4:2"` and a student who replied to a classmate in at least one week gets 1 point, from four weeks 2 points; `--bonus-csv` writes them as `id, points, note` for the [final sheet](~/tools/final-sheet/)'s Extra column. We switched to this when the 2-replies rule turned out to be what most students skipped: 97 of 115 reflections were complete, but only 27 weeks met the reply rule.

A line about AI use is counted on its own and noted. Posts after the thread's end date (read from the title, such as "10/1–10/7") are noted as late, not marked down. Rows from several accounts of one student are merged.

The marks file goes straight into the [final sheet](~/tools/final-sheet/) as a homework file.
