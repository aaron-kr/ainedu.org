---
title: "QR attendance table"
title_ko: "QR 출석표 만들기"
summary: "Turn a raw check-in log into a table of present, late and absent."
summary_ko: "출석 기록을 출석, 지각, 결석 표로 바꿉니다."
order: 90
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생 8명의 4일간 출석표. 두 번 찍은 기록 하나가 메모되어 있습니다.
  needs: |
    Python 3와 `pip install pandas`.
  howto_first:
    - |
      [QR 출석 앱](~/tools/attendance-app/)(또는 내 시스템)에서 출석 기록을 CSV로 내보내세요.
  howto:
    - |
      `ainedu-private/out`에서 수업별 표를 확인하세요.
  limits:
    - |
      수업이 없는 날 코드를 한 번이라도 찍으면 세션이 생기고 나머지 학생이 모두 결석이 됩니다.
    - |
      수업 몇 시간 전에 찍어도 출석으로 셉니다.
    - |
      피드백 파일에 이름과 학번이 있습니다. 분석하기 전에 지우세요.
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

<!-- ko -->

## 이럴 때 쓰세요
출석 시스템이 긴 시각 목록을 주는데, 학생마다 한 줄이 필요할 때 씁니다.

| 표시 | 뜻 |
|---|---|
| `.` | 출석: 지각 기준 안에 찍음 |
| `x` | 지각 |
| `/` | 결석: 기록 없음 |

## 함께 알려 주는 것
- 한 세션에서 두 번 찍은 학생
- 명단에 없는 사람의 기록

## 필요한 기록 형식
`Time`, `Class`, `Name`, `Student ID`, `Submitted`, `Feedback`, `Session ID` 열이 있는 CSV입니다. 시각은 UTC이며 한국 시간으로 바꿉니다.
