---
title: "QR attendance table"
title_ko: "QR 출석표 만들기"
summary: "Turn a raw check-in log into a table of present, late and absent."
summary_ko: "출석 기록을 출석, 지각, 결석 표로 바꿉니다."
order: 2
group: attendance
when: [weekly]
uses: [qr]
status: ready
shot: qr-attendance-processor
shot_alt: "Attendance table for eight made-up students over four class days, with one double scan noted"
file: qr_attendance_processor.ipynb
limits:
  - "One stray scan on a day without class creates a session and marks everyone else absent."
  - "A check-in hours before class still counts as present."
  - "The feedback export contains names and student numbers. Remove them before any analysis."
config: |
  "attendance": {
    "csv": "attendance_export.csv",
    "late_minutes": 15,
    "classes": [
      {
        "slug": "DC",
        "name": "DC Circuits",
        "csv_class": "DC Circuits",
        "start_hour": 9,
        "students": [
          "20990001",
          "20990002"
        ]
      }
    ]
  }
needs: |
  Python 3 and `pip install pandas`.
howto_first:
  - |
    Export the check-in log from the [QR attendance app](~/tools/attendance-app/) (or your own system) as a CSV.
howto:
  - |
    Look in `ainedu-private/out` for one table per class.
---
## Use it when
Your check-in system gives you a long list of times and you need one row per student.

| Mark | Meaning |
|---|---|
| `.` | Present: checked in within the late limit |
| `x` | Late |
| `/` | Absent: no check-in |

## What it also reports
- Students who scanned twice in one session
- Check-ins from people who are not on the roster

## The log it expects
A CSV with the columns `Time`, `Class`, `Name`, `Student ID`, `Submitted`, `Feedback` and `Session ID`. Times are in UTC and are changed to Korean time.
