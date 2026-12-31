---
title: "Repo file counter"
title_ko: "저장소 파일 수 세기"
summary: "Compare the number of files in each student repo with the teacher repo, and flag odd cases."
summary_ko: "학생 저장소와 교수자 저장소의 파일 수를 비교하고 이상한 경우를 표시합니다."
order: 130
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생들의 과제 4개에 대한 표시가 있는 표
  needs: |
    Python 3. 더 설치할 것은 없습니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
  howto:
    - |
      CSV를 열고 이상하다고 표시된 저장소부터 읽으세요.
  limits:
    - |
      시작 파일도 셉니다. 표시를 믿기 전에 학생이 커밋을 하나라도 했는지 확인하세요.
    - |
      파일 수로는 파일 안의 내용을 알 수 없습니다.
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

<!-- ko -->

## 이럴 때 쓰세요
파일 이름이 너무 제각각이라 비교할 수 없지만, 파일 수는 첫 신호로 쓸 만할 때 씁니다.

| 표시 | 점수 | 뜻 |
|---|---|---|
| `o` | 2 | 교사 저장소 파일 수의 70% 이상 |
| `~` | 1 | 40%–69% |
| `\` | 0 | 40% 미만 |

## 이상하다고 표시하는 것
- 완전히 빈 저장소
- 예상보다 파일이 두 배 넘게 많은 저장소. 빌드 폴더를 함께 올린 경우가 많습니다.
- 한 과제에 같은 사람의 저장소가 두 개
