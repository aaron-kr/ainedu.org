---
title: "Attendance check"
title_ko: "출석 대조"
summary: "Compare your own attendance file with the school system's export and list every mark that does not match."
summary_ko: "내 출석부와 학교 시스템의 출석부를 대조해 서로 다른 표시를 모두 찾아 줍니다."
order: 3
group: attendance
when: [midterm, final]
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
---
## Step one of grading

Before any score is added up, the attendance has to be right. School systems drop marks, students check in on the wrong day, and you change something in the app but forget your own file. This tool lines the two up and lists **every** difference, and which side it is on.

It only reads. Your files are never changed.

## What you get

A workbook with a Summary sheet, then two sheets per class:

| Sheet | What it shows |
|---|---|
| **grid** | Students by class days. Where the two sides agree you see the mark; where they differ you see `you | system`, coloured by kind. |
| **issues** | One row per difference: date, both marks, the raw cells, the kind, a suggested fix and a **Done?** column to tick off. Filters are on. |
| **Summary** | Each class, which side is the reference, the counts, and every one of your columns with the date it was given and how. |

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

Some systems split a class day into periods or half-periods. The tool combines them: all absent is absent, a late first period is late, and absent for only some periods shows as `m` (partly absent).

## Try it

```
python make_demo_data.py
python attendance_compare.py ainedu-demo/attendance
```

The made-up class has six planted differences and one student who appears only in the system. The picture above is that run.

## Your own classes

Put `attendance_classes.json` in your semester folder, one entry per class:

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

Leave out `mine` for a class where you only have the system export: it then lists the weeks where attendance was not taken and every mark that is not "present".

Needs `pip install openpyxl xlrd pdfplumber`.
