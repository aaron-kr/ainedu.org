---
title: "Attendance check"
title_ko: "출석 대조"
summary: "Compare your own attendance file with the school system's export and list every mark that does not match. Version 2 (--mode update) settles every class hour: any mark that is not absent wins, blue = change the system, red = update your sheet."
summary_ko: "내 출석부와 학교 시스템의 출석부를 대조해 서로 다른 표시를 모두 찾아 줍니다. 버전 2(--mode update)는 수업 시간마다 최종 표시를 정합니다. 결석이 아닌 표시가 우선이며, 파랑 = 시스템 수정, 빨강 = 내 출석부 수정입니다."
order: 280
visible: true
level: 3
group: attendance
when: [midterm, final]
uses: [excel]
status: ready
featured: true
shot: attendance-compare
shot_alt: "Grid of eight made-up students over seven class days. Six cells are coloured where the teacher's file and the system disagree, and one student appears only in the system."
file: attendance_compare.py
limits:
  - "It reads five export layouts that we met in real school systems. A new school's export needs a small reader of its own."
  - "A column with no date gets the day that agrees best with the system. In a class where almost everyone is present, several days fit equally well, so check the dates the Summary sheet marks for checking."
  - "It cannot know which side is right. It tells you which side is blank or different and suggests a fix; your messages and notes decide."
  - "The full report has names and student numbers. Share only `attendance_check_anon.xlsx`."
run_stats:
  - { n: "9", label: "classes" }
  - { n: "270", label: "students" }
  - { n: "12,150", label: "class hours settled" }
  - { n: "10", label: "seconds" }
run_note: "One real term, December 2026, version 2: 300 hours to change in the systems (blue), 94 to update in the teacher's own sheets (red)."
needs: |
  Python 3 and `pip install openpyxl xlrd pdfplumber`.
settings: attendance_compare.json
settings_name: attendance_classes.json
howto:
  - |
    Make one folder for the term's attendance. Put **both files for each class** in it: your own attendance file, and the school system's export (Excel or PDF, downloaded from the school portal).
  - |
    Download `attendance_compare.py` (button above).
  - |
    In the attendance folder, make `attendance_classes.json`: one entry per class saying which file is yours (`mine`), which is the system's (`system`), and the export layout (`system_format`). See [*Settings file*](#settings-file) below.
  - |
    Open a terminal and run:

    ```
    python attendance_compare.py "path/to/attendance"
    ```
  - |
    Open `_attendance_check/attendance_check.xlsx` in that folder. Read **Summary** first, then each class's **issues** sheet, and tick **Done?** as you fix each row.
  - |
    **End of term, version 2:** add `--mode update` to settle every class hour instead of listing differences (see [*Version 2: update absences*](#version-2-update-absences)):

    ```
    python attendance_compare.py "path/to/attendance" --mode update
    ```

    Then open `_attendance_check/attendance_update.xlsx` and work through each class's **changes** sheet.
howto_out: |
  `_attendance_check/` inside your attendance folder: `attendance_check.xlsx` (with names), `attendance_check_anon.xlsx` (codes only, safe to show someone) and `anon_key.csv` (keep private). Version 2 adds `attendance_update.xlsx` and `attendance_update_anon.xlsx`.
ko:
  shot_alt: |-
    가상 학생 8명의 7일간 출석표. 교사 파일과 시스템이 다른 칸 6개에 색이 있고, 학생 1명은 시스템에만 있습니다.
  run_note: |-
    2026년 12월, 실제 한 학기, 버전 2: 시스템에서 고칠 시간 300개(파랑), 내 출석부에서 고칠 시간 94개(빨강).
  run_labels:
    - "수업"
    - "학생"
    - "정리한 수업 시간"
    - "초"
  needs: |
    Python 3와 `pip install openpyxl xlrd pdfplumber`.
  howto_out: |
    출석 폴더 안의 `_attendance_check/`: `attendance_check.xlsx`(이름 있음), `attendance_check_anon.xlsx`(코드만 있어 남에게 보여 줘도 안전), `anon_key.csv`(공개 금지). 버전 2는 `attendance_update.xlsx`와 `attendance_update_anon.xlsx`를 더 만듭니다.
  howto:
    - |
      이번 학기 출석용 폴더를 하나 만드세요. **수업마다 파일 두 개**를 넣습니다. 내 출석부와, 학교 포털에서 내려받은 시스템 출석부(엑셀 또는 PDF)입니다.
    - |
      `attendance_compare.py`를 내려받으세요(위 버튼).
    - |
      출석 폴더에 `attendance_classes.json`을 만드세요. 수업마다 항목 하나에 내 파일(`mine`), 시스템 파일(`system`), 내보내기 형식(`system_format`)을 적습니다. 아래 [*설정 파일*](#ko-settings-file)을 보세요.
    - |
      터미널을 열고 실행하세요.

      ```
      python attendance_compare.py "path/to/attendance"
      ```
    - |
      폴더 안의 `_attendance_check/attendance_check.xlsx`를 여세요. **Summary**를 먼저 읽고 수업별 **issues** 시트를 보면서, 고친 줄마다 **Done?**에 표시하세요.
    - |
      **학기 말, 버전 2:** `--mode update`를 붙이면 차이를 나열하는 대신 모든 수업 시간의 최종 표시를 정합니다([*버전 2: 결석 정리*](#ko-version-2) 참고).

      ```
      python attendance_compare.py "path/to/attendance" --mode update
      ```

      그다음 `_attendance_check/attendance_update.xlsx`를 열고 수업별 **changes** 시트를 차례로 처리하세요.
  limits:
    - |
      실제 학교 시스템에서 만난 내보내기 형식 다섯 가지를 읽습니다. 새 학교의 형식에는 작은 읽기 코드가 따로 필요합니다.
    - |
      날짜가 없는 열에는 시스템과 가장 잘 맞는 날을 넣습니다. 거의 모두 출석한 수업에서는 여러 날이 똑같이 맞으므로, Summary 시트가 확인하라고 표시한 날짜를 살펴보세요.
    - |
      어느 쪽이 맞는지는 알 수 없습니다. 어느 쪽이 비었거나 다른지 알려 주고 수정을 제안할 뿐, 결정은 받은 메시지와 메모를 보고 교사가 합니다.
    - |
      전체 보고서에는 이름과 학번이 있습니다. 공유할 때는 `attendance_check_anon.xlsx`만 쓰세요.
---
## Use it when

Before any score is added up, the attendance has to be right. School systems drop marks, students check in on the wrong day, and you change something in the app but forget your own file. This tool lines the two up and lists **every** difference, and which side it is on.

It only reads. Your files are never changed.

## What you get

A workbook with a Summary sheet, then two sheets per class:

| Sheet | What it shows |
|---|---|
| **grid** | Students by class days. Where the two sides agree you see the mark; where they differ you see `yours | system`, coloured by kind. |
| **issues** | One row per difference: date, both marks, the raw cells, the kind, a suggested fix and a **Done?** column to tick off. Filters are on. |
| **Summary** | Each class, which side is the reference, the counts, and every one of your columns with the date it was given and how. |

### Reading a cell that differs

**Left of the bar is your own file, right of the bar is the school system.** The **issues** sheet keeps the same order: the *Your file* columns come before the *System* columns.

| Cell | Your file | School system |
|---|---|---|
| `. | /` | present | absent |
| `– | x` | no mark | late |
| `e | /` | excused | absent |
| `m | .` | partly absent | present |

| Kind | Meaning | Usual fix |
|---|---|---|
| different | both have a mark and they differ | fix the side that is not your reference |
| your file blank | the system has a mark, you have none | fill your file, or check |
| system blank | you have a mark, the system has none | enter it in the system |
| excuse on one side | one side has the excuse, the other does not | usually the side you forgot to update |
| only in one roster | a student in one file only | added or dropped late |

A second copy, `attendance_check_anon.xlsx`, uses codes (S001, S002 …) instead of names and IDs, so you can show it to a colleague, or to an AI, without sharing student data. The key stays on your computer.

## Marks it understands

| Yours | Meaning | In the system exports |
|---|---|---|
| `.` | present | `·`, `○`, or a blank |
| `x` | late | `X`, `△`, `#` |
| `/` | absent | `/`, `X` (where `X` means absent) |
| `e` `◆` `♦` | excused | `○`, `공결` |

### What `m` means

`m` is **partly absent**: the student missed some of that day's class hours, but not all of them. It comes from two places:

- **The system export splits the day into hours.** In the printed-form layout (`print_form`) every `/` is one hour absent, so `/` or `//` in a 3-hour class is `m`, and `///` is absent. A `/` plus a `#` (late) is also `m`. Set `hours_per_class` if your class is not 3 hours.
- **Your own file has two checks on one day** (two columns next to each other, such as a check at the start and after the break). Absent in one and present or late in the other is `m`.

All hours absent is `/`; late with no absence is `x`. An `m` on one side and `/` or `.` on the other usually means one side recorded the day by the hour and the other did not: check whether the student came for part of the class.

## Version 2: update absences

Version 1 (the default) *checks*: it lists every difference and leaves the decision to you. Version 2, `--mode update`, *decides*, by one rule that fits how most of us take attendance:

> Everyone starts as absent. A mark that is not "absent" was put there on purpose, so it is the right one, whichever side it is on.

It works hour by hour (a 3-hour class over 15 weeks gives 45 marks per student) and colours each hour by who has to change:

| Colour | Your sheet | System | Final mark | Do this |
|---|---|---|---|---|
| **blue** | present, late, excused or `◆` | absent (or no mark) | yours | **change the system**: the most important list |
| **red** | absent | present, late or excused | the system's | update your own sheet |
| grey | (anything) | no attendance at all that day | yours, or present | enter the day in the system if it needs one |
| none | same as the system | | | nothing |

When both sides have a different non-absent mark (late on one, present on the other), the side named in `truth` wins: blue if that is your sheet, red if it is the system.

How your marks become hour marks: one column for the day counts for every hour (late = the first hour late); two columns, a check at the start and a later one, count for the first hours and the last hour. The system's own hours are read as they are (two half-hour cells per hour in `six_cells`: half absent = late).

`attendance_update.xlsx` has, per class, a **marks** sheet (one row per student, one column per class hour, coloured) and a **changes** sheet (every blue and red hour with the date, the hour, both marks and a **Done?** column). The [final sheet]({{ '/tools/final-sheet/' | relative_url }}) puts the same 45 marks next to the homework and test scores.

## Settings file

Put `attendance_classes.json` in your attendance folder, one entry per class:

```json
{
  "year": 2026,
  "classes": [
    {"name": "Circuits", "mine": "my attendance - circuits.xlsx",
     "system": "system export - circuits.xlsx", "system_format": "six_cells", "truth": "mine"}
  ]
}
```

| Setting | Meaning |
|---|---|
| `system_format` | `six_cells` (two cells per period), `circles` (`○ △ X`, weeks of three periods), `pdf_grid` (a PDF where blank is present), `code_string` (one string of marks per student), `print_form` (a printed form: one `/` per hour absent, `#` late) |
| `truth` | `mine` if the system is unreliable and your file is the reference; `system` if your file is mostly empty |
| `date_header` | `nearest` if the date (or `3주`) sits once at the start of each week's block of columns |
| `column_dates` | set a column's date by hand, for example `{"AQ": "10-27"}` |
| `hours_per_class` | class hours per day in a `print_form` export (default 3) |
| `overrides` | version 2 only: your final decision for one student and day, for example `{"20990001": {"09-02": "x"}}`, or one mark per hour, such as `"x.x"` |

Leave out `mine` for a class where you only have the system export: it then lists the weeks where attendance was not taken and every mark that is not "present".

## Try it on the made-up class

```
python make_demo_data.py
python attendance_compare.py ainedu-demo/attendance
```

The made-up class has six planted differences and one student who appears only in the system. The picture above is that run.

<!-- ko -->

## 이럴 때 쓰세요

점수를 합산하기 전에 출석부터 맞아야 합니다. 학교 시스템에서 표시가 빠지기도 하고, 학생이 다른 날에 출석을 찍기도 하고, 앱에서는 고쳤는데 내 파일은 잊기도 합니다. 이 도구는 두 파일을 나란히 맞춰 **모든** 차이와 그 차이가 어느 쪽에 있는지 보여 줍니다.

읽기만 합니다. 원본 파일은 바뀌지 않습니다.

## 결과물

Summary 시트 하나와 수업별 시트 두 개가 있는 엑셀 파일입니다.

| 시트 | 내용 |
|---|---|
| **grid** | 학생 × 수업일. 양쪽이 같으면 표시만, 다르면 `내 것 | 시스템`이 종류별 색으로 나옵니다. |
| **issues** | 차이마다 한 줄: 날짜, 양쪽 표시, 원래 셀 값, 종류, 수정 제안, 확인용 **Done?** 열. 필터가 켜져 있습니다. |
| **Summary** | 수업별 기준 파일, 개수, 내 파일의 모든 열에 어떤 날짜를 어떻게 붙였는지. |

### 다른 칸 읽는 법

**세로줄 왼쪽은 내 파일, 오른쪽은 학교 시스템입니다.** **issues** 시트도 같은 순서로, *Your file* 열이 *System* 열보다 앞에 있습니다.

| 셀 | 내 파일 | 학교 시스템 |
|---|---|---|
| `. | /` | 출석 | 결석 |
| `– | x` | 표시 없음 | 지각 |
| `e | /` | 공결 | 결석 |
| `m | .` | 일부 결석 | 출석 |

| 종류 | 뜻 | 보통의 해결 |
|---|---|---|
| different | 양쪽에 표시가 있고 서로 다름 | 기준이 아닌 쪽을 고침 |
| your file blank | 시스템에는 있고 내 파일에는 없음 | 내 파일을 채우거나 확인 |
| system blank | 내 파일에는 있고 시스템에는 없음 | 시스템에 입력 |
| excuse on one side | 한쪽에만 공결 처리가 있음 | 대개 잊고 고치지 않은 쪽을 수정 |
| only in one roster | 한 파일에만 있는 학생 | 늦은 수강 신청이나 철회 |

두 번째 파일 `attendance_check_anon.xlsx`는 이름과 학번 대신 코드(S001, S002 …)를 씁니다. 학생 정보를 드러내지 않고 동료나 AI에게 보여 줄 수 있습니다. 코드 대조표는 내 컴퓨터에만 남습니다.

## 읽을 수 있는 표시

| 내 표시 | 뜻 | 시스템 파일에서는 |
|---|---|---|
| `.` | 출석 | `·`, `○` 또는 빈칸 |
| `x` | 지각 | `X`, `△`, `#` |
| `/` | 결석 | `/`, `X`(`X`가 결석인 시스템) |
| `e` `◆` `♦` | 공결 | `○`, `공결` |

### `m`의 뜻

`m`은 **일부 결석**입니다. 그날 수업 시간 중 일부만 빠졌다는 뜻이며, 두 가지 경우에 나옵니다.

- **시스템이 하루를 시간별로 기록할 때.** 인쇄 양식(`print_form`)에서는 `/` 하나가 1시간 결석입니다. 3시간 수업에서 `/`나 `//`는 `m`, `///`는 결석입니다. `/`와 `#`(지각)이 함께 있어도 `m`입니다. 3시간 수업이 아니면 `hours_per_class`를 설정하세요.
- **내 파일에 하루 확인이 두 번 있을 때.** 시작할 때와 쉬는 시간 뒤처럼 열 두 개가 나란히 있고, 하나는 결석, 다른 하나는 출석이나 지각이면 `m`입니다.

모든 시간 결석은 `/`, 결석 없이 늦으면 `x`입니다. 한쪽은 `m`이고 다른 쪽은 `/`나 `.`이면 대개 한쪽만 시간별로 기록한 것입니다. 그 학생이 수업 일부에 있었는지 확인하세요.

## 버전 2: 결석 정리 {#ko-version-2}

버전 1(기본값)은 *확인*합니다. 모든 차이를 보여 주고 결정은 교사에게 맡깁니다. 버전 2(`--mode update`)는 한 가지 규칙으로 *결정*합니다. 많은 교수자가 출석을 기록하는 방식에 맞춘 규칙입니다.

> 모두 결석에서 시작한다. "결석"이 아닌 표시는 누군가 일부러 넣은 것이므로, 어느 쪽에 있든 그 표시가 맞다.

시간 단위로 처리하며(3시간 수업 15주면 학생당 45개), 어느 쪽을 고쳐야 하는지 색으로 보여 줍니다.

| 색 | 내 출석부 | 시스템 | 최종 표시 | 할 일 |
|---|---|---|---|---|
| **파랑** | 출석, 지각, 공결, `◆` | 결석(또는 표시 없음) | 내 표시 | **시스템을 고치기**: 가장 중요한 목록 |
| **빨강** | 결석 | 출석, 지각, 공결 | 시스템 표시 | 내 출석부를 고치기 |
| 회색 | (무엇이든) | 그날 출석 기록이 아예 없음 | 내 표시 또는 출석 | 필요하면 시스템에 그날을 입력 |
| 없음 | 시스템과 같음 | | | 할 일 없음 |

양쪽이 모두 결석이 아니면서 서로 다르면(한쪽은 지각, 다른 쪽은 출석) `truth`에 적은 쪽을 따릅니다. 내 출석부면 파랑, 시스템이면 빨강입니다.

내 표시를 시간별로 바꾸는 방법: 하루에 열이 하나면 모든 시간에 적용합니다(지각은 첫 시간만 지각). 시작할 때와 나중에 확인한 열 두 개면 앞 시간들과 마지막 시간에 각각 적용합니다. 시스템의 시간은 그대로 읽습니다(`six_cells`에서는 1시간이 30분 칸 두 개이며, 절반만 결석이면 지각).

`attendance_update.xlsx`에는 수업마다 **marks** 시트(학생마다 한 줄, 수업 시간마다 한 열, 색 표시)와 **changes** 시트(파랑·빨강 시간 전부와 날짜, 교시, 양쪽 표시, **Done?** 열)가 있습니다. [최종 성적 시트]({{ '/tools/final-sheet/' | relative_url }})는 같은 45개 표시를 과제, 시험 점수와 나란히 놓습니다.

## 설정 파일 {#ko-settings-file}

출석 폴더에 `attendance_classes.json`을 두고 수업마다 항목을 하나씩 만드세요.

```json
{
  "year": 2026,
  "classes": [
    {"name": "Circuits", "mine": "my attendance - circuits.xlsx",
     "system": "system export - circuits.xlsx", "system_format": "six_cells", "truth": "mine"}
  ]
}
```

| 설정 | 뜻 |
|---|---|
| `system_format` | `six_cells`(교시마다 칸 두 개), `circles`(`○ △ X`, 주마다 3교시), `pdf_grid`(빈칸이 출석인 PDF), `code_string`(학생마다 표시를 이어 쓴 문자열), `print_form`(인쇄 양식: 결석 1시간마다 `/`, 지각은 `#`) |
| `truth` | 시스템을 믿기 어려워 내 파일이 기준이면 `mine`, 내 파일이 거의 비어 있으면 `system` |
| `date_header` | 날짜(또는 `3주`)가 주별 열 묶음의 첫 칸에만 있으면 `nearest` |
| `column_dates` | 열의 날짜를 직접 지정. 예: `{"AQ": "10-27"}` |
| `hours_per_class` | `print_form`에서 하루 수업 시간 수(기본 3) |
| `overrides` | 버전 2 전용: 한 학생의 하루에 대한 내 최종 결정. 예: `{"20990001": {"09-02": "x"}}`, 또는 시간마다 표시 하나씩 `"x.x"` |

시스템 파일만 있는 수업은 `mine`을 빼세요. 출석을 기록하지 않은 주와 "출석"이 아닌 모든 표시를 보여 줍니다.

## 가상 학급으로 시험해 보기

```
python make_demo_data.py
python attendance_compare.py ainedu-demo/attendance
```

가상 학급에는 일부러 넣은 차이 6개와 시스템에만 있는 학생 1명이 있습니다. 위 그림이 그 결과입니다.
