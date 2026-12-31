---
title: "Weekly repo checker"
title_ko: "주차별 저장소 확인"
summary: "See who handed in which week, for a class with one repo per assignment."
summary_ko: "과제마다 저장소가 하나인 수업에서 주차별 제출 여부를 한눈에 봅니다."
order: 140
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생 8명의 표. 4주간의 주차별 표시와 8점 만점 합계가 있습니다.
  needs: |
    Python 3. 더 설치할 것은 없습니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
  howto:
    - |
      수업별 CSV를 여세요. 학생마다 한 줄, 주차마다 한 열입니다.
  limits:
    - |
      파일 이름만 비교합니다. 아무도 손대지 않은 시작 저장소도 `o`를 받을 수 있습니다.
    - |
      교사 저장소에 파일이 없는 주는 모두 `?`로 표시됩니다.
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

<!-- ko -->

## 이럴 때 쓰세요
매주 모든 학생의 저장소를 내려받고, 반 전체를 표 하나로 보고 싶을 때 씁니다.

각 학생 저장소의 파일 이름을 그 주의 교사 저장소 파일과 비교합니다.

| 표시 | 점수 | 뜻 |
|---|---|---|
| `o` | 2 | 파일의 80% 이상이 있음 |
| `~` | 1 | 50%–79% |
| `\` | 0 | 50% 미만이거나 저장소가 없음 |

## 결과물
- 수업마다 CSV 하나, 주차마다 열 하나
- 명단에 없는 아이디의 저장소 목록과 가장 비슷한 아이디. 가상 학급에서는 `demo-cedar`를 잘못 친 `demo-ceder`를 찾아냅니다.
- 내려받지 못한 저장소 목록

## 이렇게 읽으세요
그림에서 `demo-fir`는 한 주만 잘했고 세 주는 비어 있습니다. 점수만 기록할 것이 아니라 연락해 볼 학생입니다.
