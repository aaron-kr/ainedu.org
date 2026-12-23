---
title: "Notebook homework check"
title_ko: "노트북 과제 확인"
summary: "For homework handed in as Jupyter notebooks: was each one run, did the student type anything, and when. One mark per student and assignment, ready for the gradebook."
summary_ko: "주피터 노트북으로 낸 과제를 확인합니다. 실행했는지, 직접 입력한 것이 있는지, 언제 했는지를 보고 학생·과제마다 표시를 하나씩 정해 성적표에 바로 붙여 넣을 수 있게 합니다."
order: 11.5
group: homework
when: [weekly, final]
uses: [ipynb]
status: ready
shot: ipynb-homework-check
shot_alt: "A marks table for eight made-up students and two notebook assignments: most o, four ~ (ran 3 of 8 cells, no answers, the same Colab run as another notebook) and two students with nothing."
file: ipynb_homework_check.py
run_stats:
  - { n: "614", label: "notebooks" }
  - { n: "31", label: "students" }
  - { n: "11", label: "assignments" }
  - { n: "70", label: "seconds" }
run_note: "One real class: a term of GitHub Classroom repos, December 2026. Reading each repo's git history takes most of the time; a class of Google Classroom files (384 notebooks) took 3 seconds."
needs: |
  Python 3. Nothing else to install (Git, if the notebooks come from GitHub repos).
howto:
  - |
    Get the notebooks into one folder, one sub-folder per assignment: download the repos with GitHub Classroom, run the [Google Classroom collector](~/tools/google-classroom-collector/) with `"save_files": true`, or download the Classroom folder from Google Drive.
  - |
    Optional: put your own copies of the notebooks in a folder (or keep Drive's `[Template]` files). Then *typed* means "different from yours". Without them, a cell most students share counts as yours.
  - |
    Download `ipynb_homework_check.py` (button above) and run it on the class folder. Your attendance export (`attendance_*.csv`) in or above the folder puts the rows in roster order:

    ```
    python ipynb_homework_check.py "Data Science (AM)"
    python ipynb_homework_check.py "Info Theory" --answers
    ```
  - |
    Open `ipynb_marks.csv` and paste the columns into your gradebook. `ipynb_notes.csv` says why each `~`, `|` and `\` was given.
  - |
    Check `ipynb_settings.csv`: the due dates are guesses, team projects start as `skip`. Type the 학번 for unmatched GitHub usernames and names in `account_fixes.csv`. Run again: both are kept.
howto_out: |
  Four CSV files in the class folder: `ipynb_marks.csv`, `ipynb_notes.csv`, `ipynb_settings.csv` and `account_fixes.csv`.
limits:
  - "Run means the cell has an execution count or an output. A student who ran the notebook and then cleared the outputs looks the same as one who never ran it, unless the README links to a Drive copy with outputs (listed to check by hand)."
  - "It cannot read Google Classroom comments: the Classroom API does not offer them. If students answered there, `need_answers` should be `no` for that assignment."
  - "Typed cells are found by comparing students. Two students who handed in the same answer text both look untyped there; give the originals to avoid this."
  - "Without Colab run times, a git commit date or the collector's turn-in time, it cannot tell when the work was done."
  - "The CSV files hold names and student numbers. Keep them on your computer."
---
## Use it when

Your homework is a notebook that explains a concept, and the grade is for doing it: running the code, trying things, answering the questions at the end. Opening 300 notebooks to see whether the cells have outputs takes an evening. Checking when each one was run takes longer.

## What you get

| Mark | Meaning | Points |
|---|---|---|
| `o` | ran at least half the code cells (and answered, if the assignment needs answers) | 2 |
| `~` | ran less than half; no answers after the questions; the same Colab run times as another student's notebook; or run or handed in 30+ days after the due date | 1 |
| `|` | the notebook is there (the repo was accepted) but nothing was run and nothing typed | 0 here; the final sheet gives it a setting (0.5 by default) |
| `\` | no notebook at all | 0 |

What it forgives, because it happens in every class:

- **Errors.** Colab's *Run all* stops at the first error, often an old library. The notebook counts as run up to that cell.
- **Copies.** The untouched original next to the student's run copy, or `Copy of …`: only the best-run copy counts.
- **Deleted exercises.** Only the cells that are there are counted.
- **Big files.** A notebook too large for GitHub, linked from the README instead, counts as handed in and is listed for you to check.

## How it knows

| Question | Where the answer comes from |
|---|---|
| Who | a 학번 in the file or folder name; the GitHub username in the repo name (matched with `scores.csv` or `account_fixes.csv`); a name before ` - ` in Drive downloads |
| Was it run | each code cell's execution count and outputs |
| What was typed | cells that differ from your original, or from what most students share |
| Answers | typed cells at or after the last *Questions / 문제 / 연습문제* heading in the second half of the notebook |
| When | Colab's saved run time for each cell; the student's last git commit; the turn-in time saved by the Classroom collector |

## Settings file

`ipynb_settings.csv`, one row per assignment:

| Column | Meaning |
|---|---|
| `skip` | `yes` to leave the assignment out (team projects start as `yes`) |
| `due_date` | the due date; a guess at first (the day three quarters of the students had started), marked in `due_date_guessed` |
| `min_run` | share of code cells that must have been run (default `0.5`; `0.25` for "some effort is enough") |
| `need_answers` | `yes` if the questions must be answered in the notebook |

Command-line options set the defaults: `--min-run`, `--answers`, `--late-days 30`, `--late-after 2026-12-07` (anything after this day is late), `--originals <folder>`, `--roster <csv>`.
