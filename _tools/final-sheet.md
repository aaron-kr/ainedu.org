---
title: "Final sheet"
title_ko: "최종 성적 시트"
summary: "One workbook per class for grading day: every class hour (settled against the school system), every homework, every test score, then points, the total out of 100 and a letter grade, in your own roster's order."
summary_ko: "성적 입력일을 위한 수업별 통합 시트입니다. 학교 시스템과 맞춘 모든 수업 시간의 출석, 모든 과제, 모든 시험 점수, 그리고 점수 합계와 100점 환산, 등급까지 내 명단 순서대로 담습니다."
order: 3.5
group: attendance
when: [final]
uses: [excel]
status: ready
shot: final-sheet
shot_alt: "A final sheet for nine made-up students: the last two class days with absences in red and one day's marks in blue bold for the system to change, six homework marks, midterm and final scores, points, and the total and grade coloured green, yellow, orange or black."
file: final_sheet.py
run_stats:
  - { n: "9", label: "classes" }
  - { n: "270", label: "students" }
  - { n: "58", label: "homework columns" }
  - { n: "15", label: "seconds" }
run_note: "One real term, December 2026: 12,150 class hours, the homework from 12 checker files and the scores of 13 tests in nine FINAL workbooks."
limits:
  - "It reads only what you point it to. Homework and scores that are on paper, in an LMS, or in a file it has no setting for stay blank: the Note column says which score is missing."
  - "Matching by name or by a similar account name is a guess. Those students are marked \"check\" in the Note column; a fixed `account_fixes.csv` beside the checker's file settles them for good."
  - "The weights, costs and grade cut-offs are defaults (20 / 20 / 30 / 30, late 0.5, ◆ 0.75, A+ from 95). Change them in the Settings tab to your syllabus and your school's rules."
  - "The workbook has names and student numbers. Keep it on your own computer or Drive."
needs: |
  Python 3 and `pip install openpyxl xlrd pdfplumber`, and `attendance_compare.py` in the same folder.
howto_first:
  - |
    Run the [attendance check](~/tools/attendance-compare/) once first: the final sheet uses the same `attendance_classes.json`, so everything it needs about your attendance files is already there.
settings: final_sheet.json
settings_name: attendance_classes.json
howto:
  - |
    Download `final_sheet.py` (button above) and put it next to `attendance_compare.py`.
  - |
    In `attendance_classes.json`, add a `"final"` section to each class: which homework files to read (the marks files from the [Forms homework check](~/tools/forms-homework-check/), the [notebook homework check](~/tools/ipynb-homework-check/) or the [Classroom collector](~/tools/google-classroom-collector/)), where each test score is, and the weights. See [*Settings*](#settings-for-the-final-sheet) below.
  - |
    Run it on the folder that holds `attendance_classes.json`:

    ```
    python final_sheet.py "path/to/semester"
    ```
  - |
    Open `FINAL_attendance_<class>.xlsx` in each class folder. Fix the blue hours in the school system first (the **Changes** tab lists them), then check the Note column, then adjust the **Settings** tab until the grades fit your school's rules.
howto_out: |
  `FINAL_attendance_<class>.xlsx` in each class folder, with the tabs **FINAL**, **Settings**, **Changes** and **Notes**.
---
## Use it when

It is the last week. The attendance is in two places, the homework in three, the test scores in a scanner's CSV and a column of your own sheet. This puts them side by side in one row per student, in the order of your own roster, so that each block can be copied straight into your sheet or the school system.

## What is in the FINAL tab

| Block | What it holds |
|---|---|
| **No, ID, Name, GitHub** | from your own sheet, in its order, plus any columns you name (team). When a homework file has GitHub accounts, a GitHub column is added next to the name, so names and accounts can be checked in one place. The name is found even when the school export puts it left of the student number. Students only in the system come last. |
| **Attendance** | one column per class hour (`W1` hours 1–3, `W2` …): `.` present, `x` late, `/` absent, `e` excused, `◆` your own mark. Absences red, lates yellow, excused blue, `◆` purple. Changes by the [version 2 rule]({{ '/tools/attendance-compare/' | relative_url }}#version-2-update-absences) show in the mark itself: **blue bold** with a blue edge = change the system, **red bold** = update your sheet, grey italic = the system has no attendance that day. A darker line frames each week. |
| **Homework** | `Wk1`, `Wk2` … one column per assignment (the title is above it), the best mark from every file you list: `o`, `~`, `|`, `\`. `|` (yellow) = accepted the assignment but did nothing; it counts *Homework | points* from Settings (0.5 by default). No file found is `\` (pink), never a blank. A student with no record at all says so in the Note column. |
| **Bonus work** | assignments with "bonus" in the title, and extra Classroom work that matches no homework column. It can only add points. |
| **Project** | not on this sheet. A class with a team project or a scored research paper has its own **tab at the bottom of the workbook** (Excel's sheet tabs: *FINAL · Project · Settings · Changes · Notes*). The Proj points column below looks each student's score up there by student number. See [*The Project tab*](#the-project-tab) below. |
| **Tests** | each test's version, parts, the score used (named in the Notes tab) and its notes. A test read from a CSV with no row for a student (nothing submitted) gets 0, and every 0 is red, so you know where to check. |
| **Points** | absences, lates, attendance points, homework, bonus, midterm, final, project. |
| **Out of 100** | each part divided by its full marks and multiplied by its weight, an **Extra** column (bonus or adjustment points for one student, from a CSV or typed), then the total and the **curved** total. |
| **Grade** | the letter from the cut-offs on the curved total, or F when absences reach the limit. |

The total and the grade are coloured: green from 90 (A), yellow in the 80s (B), orange in the 70s (C), red in the 60s (D), black under 60 (F). Every second row is light grey. The colours are conditional formatting, so they follow the marks and scores you change.

The formulas follow the **Settings** tab: change a weight or a cut-off and every row follows.

| Score | Formula |
|---|---|
| Attendance | class hours − `/` × 1 − `x` × 0.5 − `◆` × 0.75 − `e` × 0 |
| Homework | `o` × 2 + `~` × 1 + `|` × *Homework \| points* |
| Homework % | min(1, (homework + bonus) ÷ full marks) × weight |
| Midterm, final | the score used (several tests in one part are added up) ÷ full marks × weight |
| Total | the weighted parts + Extra |
| Curved | max(floor, min(highest, max(total, total × "multiply by" + "then add") + points for everyone)) |
| Grade | F when absences ≥ ¼ of the hours; otherwise the highest grade whose cut-off the curved total reaches |

### The project tab

The project score is kept in its own tab, so the FINAL tab stays one row per student with no team columns. Click the **Project** tab at the bottom of Excel's window (or **Research**, or whatever name the class settings give it):

- made by the [team project check]({{ '/tools/project-check/' | relative_url }}) (`--final`): one row per team with points for each part, then one row per student with the team score, peer factor and project score;
- or made by [score tab]({{ '/tools/score-tab/' | relative_url }}) from a CSV: one row per student with each scored part (lit review, paper, talk…) and editable weights.

Either way, column A is the student number and column G the project score out of 100. Change a number in the tab and the FINAL tab follows. No tab yet: the Proj column stays blank.

### Settings and borders

The **Settings** tab is in blocks: *Attendance*, *Homework*, *Weights* (with a check that they add up to 100), *Project*, *Curve* and *Grade cut-offs*, each with a bold header and an empty row between them. The FINAL tab has a thick dark line at the start of each group (attendance, homework, midterm, final, points, out of 100, grade) from the header down to the last student, so you can see where each block starts while you scroll.

### The curve

A curve is optional and starts at "no change". Two kinds sit in the Settings tab and can be used together:

- **Points added to everyone**: a blanket curve. +5 lifts every total by 5.
- **Lowest curved total** (a floor): nobody goes under it. 70 means no grade below C0; an F for too many absences still applies.
- **Scaled**: the total is multiplied by one cell, then another is added, which lifts low totals more than high ones. × 0.8 + 20 turns 40 into 52, 60 into 68 and 80 into 84, and 100 stays 100. Nobody goes down, and nobody goes over the highest curved total (100).

Row 1 of the FINAL tab shows a reminder of the usual relative-grading (상대평가) patterns: A 25–30 % and B 40–45 % with the rest C, D and F; or A 50 % and B 50 %; rarely, in a small class, A 70 % and B 30 %. Next to it is the share of each letter right now, so you can see where a curve lands before you enter grades in the school system. The sheet does not choose a curve for you: which pattern applies depends on the school and the class.

## When you have already edited the file

Typed in scores or changed the weights in row 6? A rebuild would overwrite that. Two modes change your file in place instead, after copying it to a backups folder:

```
python final_sheet.py "path/to/semester" --only ClassA --keep-edits   # new attendance, homework and GitHub cells, by student number
python final_sheet.py "path/to/semester" --restyle                    # the colours only
python final_sheet.py "path/to/semester" --only ClassA --rebuild      # a new layout that keeps what you typed
```

`--keep-edits` builds a fresh sheet aside and copies only the attendance, homework and GitHub cells into your file, matched by student number and by column title. Your scores, weights, formulas and extra columns stay. Columns that are new in the fresh build are listed; rebuild to add them.

`--rebuild` is for a new layout (a GitHub column, new tests, new marks). It builds a fresh sheet and brings back what you typed: names, the scores of tests you type yourself, your own words in the Note column, any number typed over one of the formulas (row-6 weights, a final score), the Settings values and any extra tabs (such as the [team project check]({{ '/tools/project-check/' | relative_url }})'s Project tab, as values). Attendance, homework and CSV scores come fresh from their files.

**Weights live in one place at a time: the last change wins.** Each build notes what `attendance_classes.json` said for every Settings row (a hidden column). On a rebuild, a value you changed in the json since the last build is used, and the tool says so; otherwise the value in your Settings tab stays. Change either one, never both.

## Matching students across files

Rows are matched by student number first. A file without numbers is matched by account (a GitHub column in your sheet; a GitHub account typed in `account_fixes.csv` also replaces what your sheet says), then by name (word order does not matter), then by the account maps the Classroom collector writes (`account_map.csv`, `*_roster_match.csv`). Whatever is left is paired by similar spelling, but only when one row fits exactly one student who has no work yet; those students are marked **check**. The Notes tab lists every file with how many rows it matched.

## Settings for the final sheet

Add a `"final"` section to a class in `attendance_classes.json`. Paths are relative to the folder with the json file; `folder` is where the FINAL file is written.

```json
{"name": "Circuits", "folder": "Circuits", "mine": "Circuits/my attendance.xlsx",
 "system": "exports/circuits.xlsx", "system_format": "six_cells", "truth": "mine",
 "final": {
   "keep_cols": {"GitHub": "D"},
   "homework": [
     {"file": "Circuits/homework_marks.csv", "role": "main"},
     {"file": "Circuits/_classroom/Circuits_grades_by_id.csv", "role": "upgrade"}],
   "tests": [
     {"name": "Midterm", "kind": "MID", "parts": {"Ver": "AL", "Raw": "AM", "Curved": "AP"}, "score": "Curved", "max": 100, "scale": 100},
     {"name": "Final", "kind": "FIN", "file": "Circuits/final.csv", "id": "학번",
      "parts": {"Ver": "version", "Raw": "raw", "Curved": "curved"}, "score": "Curved", "max": 100}],
   "weights": {"att": 20, "hw": 20, "mid": 30, "fin": 30, "proj": 0}}}
```

| Setting | Meaning |
|---|---|
| `keep_cols` | columns of your sheet to copy next to the name, by letter. A label with "git" or "account" in it is also used to match homework files. |
| `homework` | marks files (`o ~ | \` per assignment). `main` files make the columns; `upgrade` files can only raise a mark, matched by title or by chapter number. `strip` removes a prefix from titles, such as `"knut-2-am-"`. |
| `tests` | from your sheet (`parts` are column letters; `scale: 100` turns 0.87 into 87) or from a CSV (`parts` are header names or their beginnings; `id` is the student-number column). `score` is the part that counts; `kind` is `MID` or `FIN`. Several `FIN` tests are added up. `"manual": true` makes blank columns for scores you will type in later (an online quiz, say); its full marks still count. |
| `weights` | the five weights; change them later in the Settings tab too. |
| `extra` | optional: `[{"file": "Research/reply_bonus.csv"}]`, CSV files with `id, points, note`; the points are added to that student's total and the note goes into the Note column. Several files add up. |
| `floor` | optional: the lowest curved total, e.g. `70` = no grade below C0 (an F for absences still applies). Also a cell in Settings → Curve. |
| `project` | optional: `{"tab": "Research"}` names the tab the Proj column reads (default `Project`). Fill it with the [team project check]({{ '/tools/project-check/' | relative_url }}) or [score tab]({{ '/tools/score-tab/' | relative_url }}). |

## Try it on the made-up class

```
python make_demo_data.py
python final_sheet.py ainedu-demo/attendance
```

Without a `"final"` section you get the attendance block, the points and the grade; the picture above adds made-up homework and test files (`scripts/shot_final.py` in the site's repository).
