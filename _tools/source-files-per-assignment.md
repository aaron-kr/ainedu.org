---
title: "Source files per assignment"
title_ko: "과제별 소스 파일 수"
summary: "A table of students by assignments, showing how many source files each one wrote."
summary_ko: "학생별, 과제별 소스 파일 수를 표로 보여 줍니다."
order: 8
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
---
## Use it when
Every assignment asks for several small programs and you want to see quickly who finished how many.

Set `extension` to the file type you teach: `.c`, `.py`, `.java`, `.sql`.

## Read it like this
Look along a row for a student who is slipping, and down a column for an assignment that was too long for everyone.
