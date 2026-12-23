---
title: "Semester repo scanner"
title_ko: "학기 저장소 검사"
summary: "Check one semester-long repo per student against a list of expected files."
summary_ko: "학생마다 한 학기용 저장소가 하나일 때, 있어야 할 파일이 있는지 확인합니다."
order: 5
group: repos
when: [weekly]
uses: [github]
status: ready
shot: repo-file-scanner
shot_alt: "List of eight made-up students with files found out of thirteen and a mark"
file: repo_file_scanner.ipynb
limits:
  - "Part 1 compares students with each other. If most of the class is behind, behind looks normal."
  - "List one pattern per expected file. Two patterns for the same file count as two files."
  - "`ch1*` also matches `ch10`, `ch11` and `ch12`. Use `ch01*`."
  - "Starter files count as submitted."
config: |
  "repo_file_scanner": {
    "teacher_github": "your-username",
    "collections_root": "C:/path/to/DB",
    "repos_root": "C:/path/to/DB/db-exercises-submissions",
    "slugs": [
      "db-exercises"
    ],
    "master_files": [
      "ch01*",
      "ch02*",
      "README.md"
    ],
    "students": []
  }
needs: |
  Python 3. Nothing else to install.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
howto:
  - |
    Run Part 1, read the proposed list of expected files, and copy the ones you want into `master_files` in the settings.
  - |
    Run Part 2 and open the CSV.
howto_out: |
  `ainedu-private/out/`
---
## Use it when
Each student keeps all exercises in a single repo, and folder names differ from student to student. The scanner searches every folder, so layout does not matter.

## How it works
1. **Part 1** looks at the whole class, finds the most common number of files, and proposes a list of expected files.
2. **Part 2** checks each repo against your list. Wildcards work: `ch01*` matches `ch01.sql` and `ch01_final.sql`.

| Mark | Points | Meaning |
|---|---|---|
| `o` | 2 | 80% or more of the expected files |
| `~` | 1 | 50% to 79% |
| `\` | 0 | Less than 50% |

## What you get
A CSV with a column for every expected file, plus notes on what is missing and what is extra.
