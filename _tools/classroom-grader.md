---
title: "Weekly repo checker"
title_ko: "주차별 저장소 확인"
summary: "See who handed in which week, for a class with one repo per assignment."
summary_ko: "과제마다 저장소가 하나인 수업에서 주차별 제출 여부를 한눈에 봅니다."
order: 7
group: repos
when: [weekly]
uses: [github]
status: ready
shot: classroom-grader
shot_alt: "Table of eight made-up students with a mark for each of four weeks and a total out of eight"
file: classroom_grader.ipynb
limits:
  - "Only file names are compared. A starter repo that nobody touched can still score `o`."
  - "A week with no files in the teacher repo is marked `?` for everyone."
config: |
  "classroom_grader": {
    "teacher_github": "your-username",
    "clone_logs_glob": "C:/path/to/logs/**/log-*.txt",
    "classes": {
      "CPP": {
        "root": "C:/path/to/CPP",
        "students": [
          "kim-minsu",
          "student2"
        ]
      }
    }
  }
needs: |
  Python 3. Nothing else to install.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
howto:
  - |
    Open the CSV for each class: one row per student, one column per week.
howto_out: |
  `ainedu-private/out/`
---
## Use it when
You download every student's repo each week and want one table for the whole class.

It compares the file names in each student repo with the files in your own teacher repo for that week.

| Mark | Points | Meaning |
|---|---|---|
| `o` | 2 | 80% or more of the files are there |
| `~` | 1 | 50% to 79% |
| `\` | 0 | Less than 50%, or no repo |

## What you get
- One CSV per class, with a column for each week
- A list of repos from usernames that are not on your roster, with the closest match. In the made-up class it spots `demo-ceder`, a typo for `demo-cedar`.
- A list of repos that failed to download

## Read it like this
In the picture, `demo-fir` has one good week and three empty ones. That is a student to contact, not only a mark to record.
