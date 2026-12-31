---
title: "Semester repo scanner"
title_ko: "학기 저장소 검사"
summary: "Check one semester-long repo per student against a list of expected files."
summary_ko: "학생마다 한 학기용 저장소가 하나일 때, 있어야 할 파일이 있는지 확인합니다."
order: 120
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생 8명마다 13개 중 찾은 파일 수와 표시가 있는 목록
  needs: |
    Python 3. 더 설치할 것은 없습니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
  howto:
    - |
      1부를 실행하고, 제안된 필요 파일 목록을 읽은 뒤, 원하는 것을 설정의 `master_files`에 복사하세요.
    - |
      2부를 실행하고 CSV를 여세요.
  limits:
    - |
      1부는 학생끼리 비교합니다. 반 대부분이 뒤처져 있으면 뒤처진 것이 정상처럼 보입니다.
    - |
      필요한 파일 하나에 패턴 하나만 쓰세요. 같은 파일에 패턴이 두 개면 파일 두 개로 셉니다.
    - |
      `ch1*`은 `ch10`, `ch11`, `ch12`와도 맞습니다. `ch01*`을 쓰세요.
    - |
      시작 파일도 제출한 것으로 셉니다.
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

<!-- ko -->

## 이럴 때 쓰세요
학생마다 모든 실습을 저장소 하나에 모으고, 폴더 이름이 학생마다 다를 때 씁니다. 모든 폴더를 찾아보므로 구성은 상관없습니다.

## 작동 방식
1. **1부**는 반 전체를 보고 가장 흔한 파일 수를 찾아 필요 파일 목록을 제안합니다.
2. **2부**는 저장소마다 그 목록과 비교합니다. 와일드카드를 쓸 수 있습니다. `ch01*`은 `ch01.sql`과 `ch01_final.sql`에 맞습니다.

| 표시 | 점수 | 뜻 |
|---|---|---|
| `o` | 2 | 필요 파일의 80% 이상 |
| `~` | 1 | 50%–79% |
| `\` | 0 | 50% 미만 |

## 결과물
필요 파일마다 한 열이 있는 CSV와, 빠진 것과 더 있는 것을 적은 메모입니다.
