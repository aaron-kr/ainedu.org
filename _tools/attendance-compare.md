---
title: "Attendance check"
title_ko: "출석 대조"
summary: "Compare your own attendance file with the school system's export and list every mark that does not match. Version 2 (--mode update) settles every class hour: any mark that is not absent wins, blue = change the system, red = update your sheet."
summary_ko: "내 출석부와 학교 시스템의 출석부를 대조해 서로 다른 표시를 모두 찾아 줍니다. 버전 2(--mode update)는 수업 시간마다 최종 표시를 정합니다. 결석이 아닌 표시가 우선이며, 파랑 = 시스템 수정, 빨강 = 내 출석부 수정입니다."
order: 3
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

Leave out `mine` for a class where you only have the system export: it then lists the weeks where attendance was not taken and every mark that is not "present".

## Try it on the made-up class

```
python make_demo_data.py
python attendance_compare.py ainedu-demo/attendance
```

The made-up class has six planted differences and one student who appears only in the system. The picture above is that run.
