---
title: "Repo file counter"
title_ko: "저장소 파일 수 세기"
summary: "Compare the number of files in each student repo with the teacher repo, and flag odd cases."
summary_ko: "학생 저장소와 교수자 저장소의 파일 수를 비교하고 이상한 경우를 표시합니다."
order: 6
group: repos
when: [weekly]
uses: [github]
status: ready
shot: repo-file-counter
shot_alt: "Table of made-up students with a mark for each of four assignments"
file: repo_file_counter.ipynb
limits:
  - "Starter files count. Check that the student made at least one commit before you trust a mark."
  - "A file count says nothing about what is in the files."
config: |
  "repo_file_counter": {
    "teacher_github": "your-username",
    "root": "C:/path/to/CPP"
  }
needs: |
  Python 3. Nothing else to install.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
howto:
  - |
    Open the CSV and read the flagged repos first.
howto_out: |
  `ainedu-private/out/`
---
## Use it when
File names vary too much to compare, but the number of files is a fair first signal.

| Mark | Points | Meaning |
|---|---|---|
| `o` | 2 | 70% or more of the teacher's file count |
| `~` | 1 | 40% to 69% |
| `\` | 0 | Less than 40% |

## What it flags
- Repos that are completely empty
- Repos with more than twice the expected number of files, often a sign that a build folder was uploaded
- Two repos from the same person for one assignment
