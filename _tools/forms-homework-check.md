---
title: "Forms homework check"
title_ko: "구글 설문 과제 확인"
summary: "Turn a term of Google Forms quiz responses into one completion table by student number: submitted, half credit, or nothing, ready to paste into the gradebook."
summary_ko: "한 학기 동안 받은 구글 설문 퀴즈 응답을 학번별 완료 표로 정리합니다. 제출, 절반, 미제출로 표시해 성적표에 바로 붙여 넣을 수 있습니다."
order: 4.5
group: classroom
when: [weekly, final]
uses: [forms, excel]
status: ready
shot: forms-homework-check
shot_alt: "A completion table for eight made-up students and three quizzes: mostly o, three ~ for a low last score or a month-late first submission, and one student with nothing."
file: forms_homework_check.py
limits:
  - "Due dates are guessed from when most students submitted. Put the real dates in quiz_settings.csv, or the month-late rule is only approximate."
  - "The maximum score is the number of question columns. A quiz with ungraded questions needs its max_points corrected."
  - "A close student number (one digit wrong, two swapped) or a close name is accepted only when exactly one student fits, and is listed for you to check."
  - "The marks file holds student numbers and names. Keep it on your computer."
needs: |
  Python 3 and `pip install openpyxl`.
howto:
  - |
    **Download each quiz's responses** into one folder: Forms → Responses → the Sheets icon → File → Download → `.xlsx`.
  - |
    Put your attendance export (`attendance_<anything>.csv`, columns `id` and `name`) in the folder **above** it, or name it with `--roster`.
  - |
    Download `forms_homework_check.py` (button above) and run:

    ```
    python forms_homework_check.py "Homework Quiz Results" --since 2026-09-01
    ```
  - |
    Open `homework_marks.csv` and paste it into your gradebook. Check `homework_notes.csv` for the reasons behind each `~`.
  - |
    Type the right 학번 for unmatched rows in `id_fixes.csv`, and the real due dates in `quiz_settings.csv`, then run again. Both are kept for every later run.
howto_out: |
  Four CSV files in the responses folder: `homework_marks.csv`, `homework_notes.csv`, `id_fixes.csv` and `quiz_settings.csv`.
run_stats:
  - { n: "2", label: "classes" }
  - { n: "90", label: "students" }
  - { n: "14", label: "quizzes" }
  - { n: "1", label: "second each" }
run_note: "One real term, December 2026. About 1 in 20 submissions needed a 학번 fixed by hand."
---
## Use it when

Your homework is a Google Forms quiz used as a study guide. The score barely matters; what you grade is whether each student did it. The responses sit in one spreadsheet per quiz, with typos in the student numbers and submissions from earlier terms mixed in.

## What you get

`homework_marks.csv` has one row per student in roster order and one column per quiz:

| Mark | Meaning | Points |
|---|---|---|
| `o` | submitted | 2 |
| `~` | the last submission scored half or less, or the first came 30+ days after the due date | 1 |
| `\` | nothing submitted | 0 |

`homework_notes.csv` says why each `~` was given and lists submissions that matched no one and students who submitted nothing at all. `id_fixes.csv` lists what each unmatched student typed, with an empty `id` column for you to fill in.

## Change the rules

`--since` drops earlier terms, `--late-days 30` sets "a month late", `--half 0.5` sets the low-score line.
