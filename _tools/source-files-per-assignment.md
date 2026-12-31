---
title: "Source files per assignment"
title_ko: "과제별 소스 파일 수"
summary: "A table of students by assignments, showing how many source files each one wrote."
summary_ko: "학생별, 과제별 소스 파일 수를 표로 보여 줍니다."
order: 150
visible: false
level: 3
group: repos
when: [weekly]
uses: [github]
status: ready
shot: source-files-per-assignment
shot_alt: "Table of made-up students showing the number of C files in each of four assignments"
file: source_files_per_assignment.ipynb
limits:
  - "Starter files count."
  - "Folders must be named `<assignment>-submissions/<assignment>-<username>`."
config: |
  "source_files_per_assignment": {
    "root": "C:/path/to/C",
    "extension": ".c"
  }
needs: |
  Python 3 and `pip install pandas`.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
howto:
  - |
    Set `extension` to the file type you teach (`.c`, `.py`, `.java`, `.sql`).
  - |
    Open the table: students down the side, assignments across the top.
howto_out: |
  `ainedu-private/out/`
ko:
  shot_alt: |-
    가상 학생들의 과제 4개마다 C 파일 수를 보여 주는 표
  needs: |
    Python 3와 `pip install pandas`.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
  howto:
    - |
      `extension`을 가르치는 파일 종류(`.c`, `.py`, `.java`, `.sql`)로 바꾸세요.
    - |
      표를 여세요. 세로는 학생, 가로는 과제입니다.
  limits:
    - |
      시작 파일도 셉니다.
    - |
      폴더 이름이 `<과제>-submissions/<과제>-<아이디>` 형식이어야 합니다.
---
## Use it when
Every assignment asks for several small programs and you want to see quickly who finished how many.

Set `extension` to the file type you teach: `.c`, `.py`, `.java`, `.sql`.

## Read it like this
Look along a row for a student who is slipping, and down a column for an assignment that was too long for everyone.

<!-- ko -->

## 이럴 때 쓰세요
과제마다 작은 프로그램을 여러 개 쓰게 하고, 누가 몇 개를 끝냈는지 빨리 보고 싶을 때 씁니다.

`extension`을 가르치는 파일 종류로 바꾸세요: `.c`, `.py`, `.java`, `.sql`.

## 이렇게 읽으세요
가로로 보면 점점 뒤처지는 학생이, 세로로 보면 모두에게 너무 길었던 과제가 보입니다.
