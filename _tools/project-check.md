---
title: "Team project check"
title_ko: "팀 프로젝트 점검"
summary: "Goes through every team repo for the parts of a data-science project (README, proposal, EDA, model, feature and final-tuning notebooks, report, slides), adds the presentation ratings, and writes one score per team, with a peer factor per student for the team-member feedback."
summary_ko: "팀 저장소마다 데이터 과학 프로젝트의 각 단계(README, 제안서, EDA·모델·특징·최종 튜닝 노트북, 보고서, 발표 자료)를 확인하고, 발표 평가를 더해 팀 점수를 냅니다. 팀원 평가용 학생별 보정 칸도 있습니다."
order: 10.5
group: repos
when: [final, end]
uses: [github, ipynb, excel]
status: ready
shot: project-check
shot_alt: "Four made-up team repos: marks for README, proposal, four notebooks, report and slides, the talk ratings from the teacher and the students, and the team scores 100, 86.6, 76.85 and 20, with notes such as 'Final tuning: not run' and 'no talk rating'."
file: project_check.py
run_stats:
  - { n: "16", label: "team repos" }
  - { n: "51", label: "students" }
  - { n: "1,120", label: "talk ratings" }
run_note: "Two real classes, December 2026: 66 notebooks and about 2,000 files. Fourteen of sixteen teams had every part; one had not presented."
needs: |
  Python 3, Git, and `pip install openpyxl` for the Project tab.
howto:
  - |
    Download `project_check.py`, `teachers.py` and the spec [ml-team-project.json](~/downloads/ml-team-project.json) into one folder. Change the spec's file names, points and words to your own project.
  - |
    Get the team repos into one folder with GitHub Classroom (a group assignment gives one repo per team). Export the presentation ratings from the [feedback app](~/tools/feedback-app/), with the participation list (student number and team).
  - |
    Run it, first without a FINAL sheet to see the marks:

    ```
    python project_check.py "team repos" ml-team-project.json --ratings ratings.csv --repos-like group
    python project_check.py "team repos" ml-team-project.json --ratings ratings.csv --members participation.csv --final FINAL_attendance_Data.xlsx --repos-like group
    ```

    With the team-member feedback form (Google Forms responses), add `--feedback responses.xlsx`. If one form serves two sections, add `--feedback-filter` with a word from the section answer, such as `--feedback-filter PM`. Run it again whenever more answers come in: your changes in the Project tab stay.
  - |
    Open the **Project** tab (a tab at the bottom of the workbook). Check the points and the notes, type over any number you disagree with. The **peer factor** comes from the Peer tab when you gave the feedback form; type your own over it where you know better (blank = 1, 0 = no project points, 1.1 = 10 % more, capped at 100).
howto_out: |
  `project_check.csv` next to the repos, or with `--final` a **Project** tab in your [final sheet](~/tools/final-sheet/) (backed up first) whose scores fill the FINAL tab's Proj column.
limits:
  - "It checks that the parts are there and were run, not that they are good. Your rating of the talk is where quality comes in, and you can change every mark."
  - "A file found only by what it says, not by its name, is noted \"check\"."
  - "Who did what is not in one team repo, since one student often pushes everything. Commits are listed per team for context only; the peer factor comes from what teammates say, and you can change it."
  - "Early in the feedback, one teammate's rating can decide a factor. Look at the number of ratings before you trust a low one."
  - "PDF and PowerPoint text is not read, only found. Reports in Word, HWPX, Markdown or a notebook are read to look for each member's role."
---
## Use it when

The teams have presented and the repos are in. Each one is laid out a little differently: notebooks in `Notebooks/`, in week folders, or one big `main.ipynb`; the report as HWPX, Word or PDF; the proposal named 제안서, Proposal or 계획서. Opening sixteen repos and ticking nine boxes each takes a long afternoon.

## How it marks a repo

For each item in the spec, in this order:

1. **By name**: a file whose path matches the item's words (`eda|탐색`, `final.?tun|최종`), with the right extension.
2. **By contents**: a notebook that does the step inside a bigger notebook (`GridSearchCV`, `.describe()`), or `.py` scripts instead of notebooks, or a proposal named something else.
3. **The points**: each part gets a share of its points from what is there, rounded to half a point:
   - a notebook: half for being there, more for having outputs (it was run), for the share of code cells, and for using the step's technique (`GridSearchCV` for tuning); never more than 60 % when it was not run;
   - `.py` scripts instead of notebooks: 85 %; a link only (Google Slides, Canva): 80 %;
   - a document: 60 % plus up to 40 % for its length;
   - nothing found: 0.

   You can still type `o`, `~` or `\` in a part (full, the `~` share, nothing), or any number.

The README counts as `o` when it has at least five lines that are not in your template. Slides can also be a Google Slides, Canva or Gamma link in a README. A demo app (Streamlit, Gradio, Flask, `app.py`) earns the spec's extra points.

## The talk score

The ratings export has one row per rater, team and criterion (1–5). The rater with the longest comments is taken as you. The talk score is your average × 60% + the students' average × 40%, full points at 4.5 of 5. All three numbers are cells in the Project tab.

## The Project tab

| Part | What it holds |
|---|---|
| Settings row | the `~` share, your weight, the "full at" rating, the cap |
| Team table | the marks (coloured), the talk ratings, extra work, points, talk points, team score, commits, authors, active weeks, notes |
| Student table | ID, name, team (your Team column first, then the participation list, then commits), commits, team score, **peer factor**, project score |

A student with commits in another team's repo, or with no team at all, gets a note.

### A student who did nothing

The student table has an **Inactive** column. It says `y` by itself when the teammates' average for that student is 1.5 or less, or when their comments say the student did nothing ("did nothing", "아무것도", "참여하지 않"…). An inactive student gets at most 30 % of the team score (a cell at the top), so the team's work does not carry them. Type `y` or `n` to decide yourself; reruns keep it.

Should the rest of the team lose points for not bringing that student in? The cell "teammates lose" is there, but it starts at 0, and we suggest leaving it: a student who stops coming is rarely something classmates can fix, and the team already did the missing share of the work.

## The Peer tab (team-member feedback)

The form asks each student to rate every teammate, themselves first, from 1 to 5, and to say whether they met deadlines, what they did and anything else. For each student the Peer tab shows:

| Column | What it holds |
|---|---|
| Ratings, Average, Lowest | the scores from teammates (their own rating is not counted) |
| Self | their rating of themselves, to compare |
| Not on time | how many teammates did not answer "yes" to the deadline question |
| Peer factor | max(lowest, min(1, average ÷ 3.5)): 3.5 or more keeps the full team score, 2 gives 57 %. "Full at" and "lowest" are cells at the top |
| What they did, Comments | what the teammates wrote |

Names are matched to your class list, and one answer counts as one team, so a student who had no team yet is placed in it. A student named with another team gets "check the team". When a student answered twice, the latest answer counts.
