---
title: "Final sheet"
title_ko: "최종 성적 시트"
summary: "One workbook per class for grading day: every class hour (settled against the school system), every homework, every test score, then points, the total out of 100 and a letter grade, in your own roster's order."
summary_ko: "성적 입력일을 위한 수업별 통합 시트입니다. 학교 시스템과 맞춘 모든 수업 시간의 출석, 모든 과제, 모든 시험 점수, 그리고 점수 합계와 100점 환산, 등급까지 내 명단 순서대로 담습니다."
order: 360
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생 9명의 최종 성적 시트. 마지막 이틀의 출석에서 결석은 빨강, 시스템에서 고칠 표시는 굵은 파랑이고, 과제 6개, 중간·기말 점수, 점수 합계, 초록·노랑·주황·검정으로 표시한 총점과 등급이 있습니다.
  run_note: |-
    2026년 12월, 실제 한 학기: 수업 시간 12,150개, 점검 파일 12개의 과제, 시험 13개의 점수를 최종 성적 시트 9개에 모았습니다.
  run_labels:
    - "수업"
    - "학생"
    - "과제 열"
    - "초"
  needs: |
    Python 3와 `pip install openpyxl xlrd pdfplumber`, 그리고 같은 폴더에 `attendance_compare.py`.
  howto_out: |
    수업 폴더마다 `FINAL_attendance_<수업>.xlsx`. **FINAL**, **Settings**, **Changes**, **Notes** 탭이 있습니다.
  howto_first:
    - |
      먼저 [출석 대조](~/tools/attendance-compare/)를 한 번 실행하세요. 최종 성적 시트도 같은 `attendance_classes.json`을 쓰므로 출석 파일에 필요한 정보가 이미 다 들어 있습니다.
  howto:
    - |
      `final_sheet.py`를 내려받아(위 버튼) `attendance_compare.py` 옆에 두세요.
    - |
      `attendance_classes.json`의 수업마다 `"final"` 항목을 더하세요. 읽을 과제 파일([구글 설문 과제 확인](~/tools/forms-homework-check/), [노트북 과제 확인](~/tools/ipynb-homework-check/), [클래스룸 수집기](~/tools/google-classroom-collector/)의 결과), 시험 점수가 있는 곳, 반영 비율을 적습니다. 아래 [*설정*](#ko-final-settings)을 보세요.
    - |
      `attendance_classes.json`이 있는 폴더에 실행하세요.

      ```
      python final_sheet.py "path/to/semester"
      ```
    - |
      수업 폴더마다 있는 `FINAL_attendance_<수업>.xlsx`를 여세요. 먼저 파란 시간을 학교 시스템에서 고치고(**Changes** 탭에 목록이 있습니다), Note 열을 확인한 뒤, 등급이 학교 규정에 맞을 때까지 **Settings** 탭을 조정하세요.
  limits:
    - |
      알려 준 파일만 읽습니다. 종이나 LMS에 있는 과제와 점수, 설정하지 않은 파일은 빈칸으로 남고, Note 열에 어떤 점수가 없는지 나옵니다.
    - |
      이름이나 비슷한 계정 이름으로 맞춘 것은 추측입니다. 그런 학생은 Note 열에 "check"로 표시됩니다. 과제 파일 옆의 `account_fixes.csv`를 고치면 완전히 해결됩니다.
    - |
      반영 비율, 감점, 등급 기준은 기본값입니다(20 / 20 / 30 / 30, 지각 0.5, ◆ 0.75, A+는 95부터). Settings 탭에서 강의계획서와 학교 규정에 맞게 바꾸세요.
    - |
      이름과 학번이 있는 파일입니다. 내 컴퓨터나 드라이브에만 두세요.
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
| **Points** | absences, lates, attendance points, homework, bonus, midterm, final, project. The absence count is pink from 6 hours, red at 11 and bold red from 12, the F line of a 45-hour course. |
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
| `homework` | marks files (`o ~ | \` per assignment). `main` files make the columns; `upgrade` files can only raise a mark, matched by title or by chapter number. `strip` removes a prefix from titles, such as `"course-2-am-"`. |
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

<!-- ko -->

## 이럴 때 쓰세요

마지막 주입니다. 출석은 두 곳에, 과제는 세 곳에, 시험 점수는 스캐너의 CSV와 내 시트의 한 열에 있습니다. 이 도구는 이를 학생마다 한 줄로, 내 명단 순서대로 나란히 놓습니다. 묶음마다 내 시트나 학교 시스템에 그대로 복사할 수 있습니다.

## FINAL 탭의 내용

| 묶음 | 내용 |
|---|---|
| **No, ID, Name, GitHub** | 내 시트의 순서대로 가져오고, 지정한 열(팀 등)도 더합니다. 과제 파일에 깃허브 계정이 있으면 이름 옆에 GitHub 열이 생겨 이름과 계정을 한곳에서 확인할 수 있습니다. 학교 파일에서 이름이 학번 왼쪽에 있어도 찾습니다. 시스템에만 있는 학생은 맨 뒤에 나옵니다. |
| **출석** | 수업 시간마다 한 열(`W1` 1–3시간, `W2` …): `.` 출석, `x` 지각, `/` 결석, `e` 공결, `◆` 내 별도 표시. 결석은 빨강, 지각은 노랑, 공결은 파랑, `◆`는 보라입니다. [버전 2 규칙]({{ '/tools/attendance-compare/' | relative_url }}#ko-version-2)에 따른 변경은 표시 자체에 나타납니다: 파란 테두리의 **굵은 파랑** = 시스템을 고침, **굵은 빨강** = 내 시트를 고침, 회색 기울임 = 그날 시스템에 출석이 없음. 주마다 진한 선으로 구분합니다. |
| **과제** | `Wk1`, `Wk2` … 과제마다 한 열(위에 제목), 나열한 모든 파일 중 가장 좋은 표시: `o`, `~`, `|`, `\`. `|`(노랑)은 과제를 받았지만 아무것도 하지 않은 경우로, Settings의 *Homework | points* 값(기본 0.5)을 받습니다. 파일이 없으면 빈칸이 아니라 `\`(분홍)입니다. 기록이 전혀 없는 학생은 Note 열에 나옵니다. |
| **보너스 과제** | 제목에 "bonus"가 있는 과제와, 어떤 과제 열에도 맞지 않는 클래스룸 제출물. 점수를 더하기만 합니다. |
| **프로젝트** | 이 시트에는 없습니다. 팀 프로젝트나 점수를 매긴 논문이 있는 수업은 **엑셀 아래쪽에 별도 탭**이 있습니다(*FINAL · Project · Settings · Changes · Notes*). 아래 Proj 점수 열이 학번으로 그 탭의 점수를 찾습니다. [*Project 탭*](#ko-project-tab)을 보세요. |
| **시험** | 시험마다 버전, 구성별 점수, 반영한 점수(이름은 Notes 탭에), 메모. CSV에 그 학생의 줄이 없으면(미제출) 0점이며, 0점은 모두 빨강이라 확인할 곳을 알 수 있습니다. |
| **점수** | 결석, 지각, 출석 점수, 과제, 보너스, 중간, 기말, 프로젝트. 결석 시간은 6시간부터 분홍, 11시간은 빨강, 12시간(45시간 수업의 F 기준)부터 굵은 빨강입니다. |
| **100점 환산** | 항목별로 만점으로 나누고 반영 비율을 곱한 값, **Extra** 열(한 학생의 보너스나 조정 점수, CSV 또는 직접 입력), 총점, **곡선 적용** 총점. |
| **등급** | 곡선 적용 총점과 기준 점수로 정한 등급. 결석이 한도에 이르면 F. |

총점과 등급에는 색이 있습니다. 90 이상(A) 초록, 80점대(B) 노랑, 70점대(C) 주황, 60점대(D) 빨강, 60 미만(F) 검정입니다. 한 줄씩 건너 연한 회색입니다. 조건부 서식이라 표시나 점수를 바꾸면 색도 따라 바뀝니다.

수식은 **Settings** 탭을 따릅니다. 비율이나 기준 점수를 바꾸면 모든 줄이 바뀝니다.

| 점수 | 수식 |
|---|---|
| 출석 | 수업 시간 − `/` × 1 − `x` × 0.5 − `◆` × 0.75 − `e` × 0 |
| 과제 | `o` × 2 + `~` × 1 + `|` × *Homework \| points* |
| 과제 % | min(1, (과제 + 보너스) ÷ 만점) × 비율 |
| 중간, 기말 | 반영 점수(한 항목에 시험이 여러 개면 합산) ÷ 만점 × 비율 |
| 총점 | 반영 점수의 합 + Extra |
| 곡선 적용 | max(최저점, min(최고점, max(총점, 총점 × "multiply by" + "then add") + 전체 가산점)) |
| 등급 | 결석이 수업 시간의 ¼ 이상이면 F, 아니면 곡선 적용 총점이 넘는 가장 높은 등급 |

### Project 탭 {#ko-project-tab}

프로젝트 점수는 별도 탭에 있어, FINAL 탭에는 팀 열 없이 학생마다 한 줄만 있습니다. 엑셀 창 아래쪽의 **Project** 탭(또는 **Research** 등 수업 설정에 적은 이름)을 누르세요.

- [팀 프로젝트 점검]({{ '/tools/project-check/' | relative_url }})(`--final`)이 만든 탭: 팀마다 항목별 점수 한 줄, 이어서 학생마다 팀 점수, 동료 평가 계수, 프로젝트 점수 한 줄
- 또는 CSV로 [점수 탭]({{ '/tools/score-tab/' | relative_url }})이 만든 탭: 학생마다 항목별 점수(문헌 검토, 논문, 발표 …)와 바꿀 수 있는 가중치

어느 쪽이든 A열은 학번, G열은 100점 만점 프로젝트 점수입니다. 탭의 숫자를 바꾸면 FINAL 탭도 바뀝니다. 탭이 아직 없으면 Proj 열은 빈칸입니다.

### 설정과 테두리

**Settings** 탭은 *Attendance*, *Homework*, *Weights*(합이 100인지 확인), *Project*, *Curve*, *Grade cut-offs* 묶음으로 나뉘고, 묶음마다 굵은 제목과 빈 줄이 있습니다. FINAL 탭은 묶음(출석, 과제, 중간, 기말, 점수, 100점 환산, 등급)이 시작되는 곳에 머리글부터 마지막 학생까지 굵고 진한 선이 있어, 스크롤해도 어디서 시작하는지 보입니다.

### 곡선(점수 조정)

곡선은 선택이며 처음에는 "변화 없음"입니다. Settings 탭에 있는 방법을 함께 쓸 수 있습니다.

- **전체 가산점**: 모두에게 같은 점수를 더합니다. +5면 모든 총점이 5점 오릅니다.
- **곡선 적용 최저점**: 아무도 이 점수 아래로 내려가지 않습니다. 70이면 C0 미만 등급이 없습니다. 결석이 너무 많아 받는 F는 그대로입니다.
- **비례 조정**: 총점에 한 셀의 값을 곱하고 다른 셀의 값을 더합니다. 낮은 점수가 더 많이 오릅니다. × 0.8 + 20이면 40은 52, 60은 68, 80은 84가 되고 100은 그대로입니다. 점수가 내려가는 사람은 없고, 최고점(100)을 넘는 사람도 없습니다.

FINAL 탭 1행에는 흔한 상대평가 비율이 적혀 있습니다: A 25–30%, B 40–45%, 나머지 C·D·F. 또는 A 50%, B 50%. 드물게 소규모 수업에서는 A 70%, B 30%. 그 옆에 지금 등급별 비율이 나와, 학교 시스템에 입력하기 전에 곡선의 결과를 볼 수 있습니다. 어떤 비율을 쓸지는 학교와 수업마다 다르므로 시트가 대신 정하지 않습니다.

## 이미 파일을 고쳤다면

점수를 입력했거나 6행의 비율을 바꾸었나요? 다시 만들면 덮어쓰게 됩니다. 아래 방법은 먼저 백업 폴더에 사본을 만든 뒤, 입력한 내용을 지키면서 고칩니다.

```
python final_sheet.py "path/to/semester" --only ClassA --keep-edits   # new attendance, homework and GitHub cells, by student number
python final_sheet.py "path/to/semester" --restyle                    # the colours only
python final_sheet.py "path/to/semester" --only ClassA --rebuild      # a new layout that keeps what you typed
```

`--keep-edits`는 새 시트를 따로 만들고 출석, 과제, 깃허브 셀만 학번과 열 제목으로 맞춰 내 파일에 옮깁니다. 점수, 비율, 수식, 추가한 열은 그대로입니다. 새로 생긴 열은 목록으로 알려 주며, 추가하려면 다시 만들어야 합니다.

`--rebuild`는 배치가 바뀔 때 씁니다(깃허브 열, 새 시험, 새 표시). 새 시트를 만들고 직접 입력한 것을 되살립니다: 이름, 직접 입력하는 시험의 점수, Note 열에 쓴 말, 수식 위에 입력한 숫자(6행의 비율, 최종 점수), Settings 값, 추가한 탭([팀 프로젝트 점검]({{ '/tools/project-check/' | relative_url }})의 Project 탭 등, 값으로). 출석, 과제, CSV 점수는 파일에서 새로 읽습니다.

**비율은 한 번에 한 곳에서만 바꾸세요. 마지막 변경이 적용됩니다.** 만들 때마다 `attendance_classes.json`의 값을 숨긴 열에 적어 둡니다. 다시 만들 때 json 값이 지난번과 다르면 그 값을 쓰고 알려 줍니다. 그렇지 않으면 Settings 탭의 값이 남습니다. 둘 중 하나만 바꾸고, 둘 다 바꾸지 마세요.

## 파일 사이에서 학생 맞추기

먼저 학번으로 맞춥니다. 학번이 없는 파일은 계정(내 시트의 GitHub 열, `account_fixes.csv`에 적은 계정이 내 시트보다 우선)으로, 그다음 이름(어순은 무관)으로, 그다음 클래스룸 수집기가 만든 계정 대조표(`account_map.csv`, `*_roster_match.csv`)로 맞춥니다. 남은 것은 비슷한 철자로 짝을 짓되, 아직 과제가 없는 학생 한 명에게만 정확히 맞을 때만 짝짓고 **check**로 표시합니다. Notes 탭에 파일마다 몇 줄이 맞았는지 나옵니다.

## 최종 성적 시트 설정 {#ko-final-settings}

`attendance_classes.json`의 수업에 `"final"` 항목을 더하세요. 경로는 json 파일이 있는 폴더 기준이고, `folder`는 FINAL 파일을 저장할 곳입니다.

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

| 설정 | 뜻 |
|---|---|
| `keep_cols` | 이름 옆에 복사할 내 시트의 열(열 문자). 이름에 "git"이나 "account"가 있으면 과제 파일을 맞추는 데도 씁니다. |
| `homework` | 과제 표시 파일(과제마다 `o ~ | \`). `main` 파일이 열을 만들고, `upgrade` 파일은 제목이나 단원 번호로 맞춰 표시를 올리기만 합니다. `strip`은 `"course-2-am-"` 같은 제목 앞부분을 지웁니다. |
| `tests` | 내 시트에서 읽거나(`parts`는 열 문자, `scale: 100`은 0.87을 87로 바꿈) CSV에서 읽습니다(`parts`는 머리글이나 그 앞부분, `id`는 학번 열). `score`는 반영할 점수, `kind`는 `MID` 또는 `FIN`입니다. `FIN` 시험이 여러 개면 합산합니다. `"manual": true`는 나중에 입력할 빈 열을 만듭니다(온라인 퀴즈 등). 그 만점은 그대로 계산에 들어갑니다. |
| `weights` | 반영 비율 다섯 개. 나중에 Settings 탭에서도 바꿀 수 있습니다. |
| `extra` | 선택: `[{"file": "Research/reply_bonus.csv"}]`. `id, points, note`가 있는 CSV의 점수를 그 학생의 총점에 더하고 메모를 Note 열에 넣습니다. 파일이 여러 개면 합산합니다. |
| `floor` | 선택: 곡선 적용 최저점. `70`이면 C0 미만 등급이 없습니다(결석으로 받는 F는 그대로). Settings → Curve에도 있습니다. |
| `project` | 선택: `{"tab": "Research"}`는 Proj 열이 읽을 탭 이름입니다(기본 `Project`). [팀 프로젝트 점검]({{ '/tools/project-check/' | relative_url }})이나 [점수 탭]({{ '/tools/score-tab/' | relative_url }})으로 채우세요. |

## 가상 학급으로 시험해 보기

```
python make_demo_data.py
python final_sheet.py ainedu-demo/attendance
```

`"final"` 항목이 없으면 출석, 점수, 등급만 나옵니다. 위 그림에는 가상 과제와 시험 파일을 더했습니다(사이트 저장소의 `scripts/shot_final.py`).
