---
title: "SQL exam grader"
title_ko: "SQL 실기 채점"
summary: "Runs each student's exam SQL file on a throwaway local MySQL server and scores it against your reference solution: the tables it built, the results it printed, the rows left at the end. It also counts weekly SQL homework."
summary_ko: "학생의 실기 SQL 파일을 내 컴퓨터의 임시 MySQL 서버에서 실행하고, 만든 테이블과 출력한 결과, 마지막에 남은 데이터를 모범 답안과 비교해 채점합니다. 주별 SQL 과제 개수도 셉니다."
order: 250
visible: false
level: 3
group: exams
when: [midterm, final, weekly]
uses: [sql]
status: ready
shot: sql-exam-grader
shot_alt: "Scores for five made-up repos on a 30-point demo exam: one full marks, and the others losing points for a missing UNIQUE, an unsorted result, a wrong table name, an UPDATE without WHERE and missing screenshots, each with a short note."
file: sql_grade.py
run_stats:
  - { n: "34", label: "repos" }
  - { n: "59", label: "exam files run" }
  - { n: "558", label: "SQL files counted" }
  - { n: "39", label: "seconds" }
run_note: "One real class, December 2026: a midterm and a final practical (5 and 6 seconds) and a term of weekly homework (28 seconds, most of it reading git history)."
needs: |
  Python 3 and `pip install pymysql`, Git, and a MySQL or MariaDB server that is only for grading (see step 1).
howto:
  - |
    Start a throwaway database server on your own computer. MariaDB's Windows zip needs no installer: unzip it, then

    ```
    bin\mariadb-install-db.exe --datadir=C:\grading\data --port=3399
    bin\mariadbd.exe --defaults-file=C:\grading\data\my.ini --console
    ```

    Add `bind-address=127.0.0.1`, `character-set-server=utf8mb4` and an empty `secure-file-priv` folder to `my.ini` first. Every run drops all databases on it except the system ones, so never point it at a real server.
  - |
    Get the repos into one folder, one sub-folder per student (`<prefix><GitHub account>`), with GitHub Classroom or the [Google Classroom collector](~/tools/google-classroom-collector/).
  - |
    Write the exam's reference solution as an `.sql` file and a spec next to it. Start from the demo pair: [demo-shop.json](~/downloads/demo-shop.json) and [demo-shop.sql](~/downloads/demo-shop.sql); see [*The spec*](#the-spec) below.
  - |
    Run it, once per exam:

    ```
    python sql_grade.py exam "DB repos" midterm.json --prefix db-files-
    python sql_grade.py homework "DB repos" --prefix db-files- --start 2026-09-02
    ```
  - |
    Open `sql_exam_<spec>.csv` and `sql_homework.csv`. Type the 학번 for each GitHub account in `account_fixes.csv` (account, id) and run again: the rows get the student numbers the [final sheet](~/tools/final-sheet/) reads.
howto_out: |
  `sql_exam_<spec>.csv` (one row per repo: points per problem, total, screenshots, notes) and `sql_homework.csv` (`SQL1 … SQLn` and `ERD` marks), both in the repos folder.
limits:
  - "It checks results, not style or comments. Two queries that print the same rows get the same points. A written answer in a comment gets points only for the words you list in the spec, so those rows say \"check\"."
  - "It runs on MariaDB. A few MySQL-only features behave differently; run your reference solution through it once and look at its score."
  - "It never opens the screenshots: it only counts image files next to the SQL."
  - "Student SQL runs on your computer. Statements that create users, grant rights, read or write files, or stop the server are skipped and noted. Still, use a server that holds nothing else."
  - "The CSV files hold GitHub accounts and student numbers. Keep them on your computer."
ko:
  shot_alt: |-
    30점 만점 예제 시험의 가상 저장소 5개 점수. 하나는 만점이고, 나머지는 UNIQUE 누락, 정렬하지 않은 결과, 틀린 테이블 이름, WHERE 없는 UPDATE, 스크린샷 누락으로 점수를 잃었으며 각각 짧은 메모가 있습니다.
  run_note: |-
    2026년 12월, 실제 수업 하나: 중간·기말 실기(5초와 6초)와 한 학기 주별 과제(28초, 대부분 git 기록을 읽는 시간).
  run_labels:
    - "저장소"
    - "실행한 시험 파일"
    - "센 SQL 파일"
    - "초"
  needs: |
    Python 3와 `pip install pymysql`, Git, 그리고 채점에만 쓰는 MySQL 또는 MariaDB 서버(1단계 참고).
  howto_out: |
    저장소 폴더에 `sql_exam_<기준>.csv`(저장소마다 한 줄: 문제별 점수, 합계, 스크린샷, 메모)와 `sql_homework.csv`(`SQL1 … SQLn`과 `ERD` 표시).
  howto:
    - |
      내 컴퓨터에 임시 데이터베이스 서버를 띄우세요. MariaDB의 Windows zip은 설치가 필요 없습니다. 압축을 풀고 다음을 실행하세요.

      ```
      bin\mariadb-install-db.exe --datadir=C:\grading\data --port=3399
      bin\mariadbd.exe --defaults-file=C:\grading\data\my.ini --console
      ```

      먼저 `my.ini`에 `bind-address=127.0.0.1`, `character-set-server=utf8mb4`, 빈 폴더를 가리키는 `secure-file-priv`를 넣으세요. 실행할 때마다 시스템용을 뺀 모든 데이터베이스를 지우므로, 실제 서버에는 절대 연결하지 마세요.
    - |
      저장소를 한 폴더에, 학생마다 하위 폴더 하나(`<접두어><깃허브 계정>`)로 모으세요. GitHub Classroom이나 [구글 클래스룸 수집기](~/tools/google-classroom-collector/)를 쓰면 됩니다.
    - |
      시험의 모범 답안을 `.sql` 파일로 쓰고, 그 옆에 기준 파일을 만드세요. 예제 [demo-shop.json](~/downloads/demo-shop.json)과 [demo-shop.sql](~/downloads/demo-shop.sql)에서 시작하세요. 아래 [*기준 파일*](#ko-spec)을 보세요.
    - |
      시험마다 한 번씩 실행하세요.

      ```
      python sql_grade.py exam "DB repos" midterm.json --prefix db-files-
      python sql_grade.py homework "DB repos" --prefix db-files- --start 2026-09-02
      ```
    - |
      `sql_exam_<기준>.csv`와 `sql_homework.csv`를 여세요. 깃허브 계정마다 학번을 `account_fixes.csv`(account, id)에 입력하고 다시 실행하면, [최종 성적 시트](~/tools/final-sheet/)가 읽는 학번이 줄마다 들어갑니다.
  limits:
    - |
      결과만 확인하며 스타일이나 주석은 보지 않습니다. 같은 줄을 출력하는 두 쿼리는 같은 점수를 받습니다. 주석에 쓴 서술형 답은 기준 파일에 적은 단어가 있을 때만 점수를 받으므로, 그런 줄에는 "check"가 붙습니다.
    - |
      MariaDB에서 실행합니다. MySQL에만 있는 몇 가지 기능은 다르게 작동하니, 모범 답안을 먼저 한 번 채점해 점수를 확인하세요.
    - |
      스크린샷은 열지 않고 SQL 옆의 그림 파일 수만 셉니다.
    - |
      학생의 SQL이 내 컴퓨터에서 실행됩니다. 사용자를 만들거나, 권한을 주거나, 파일을 읽고 쓰거나, 서버를 멈추는 문장은 건너뛰고 메모합니다. 그래도 다른 것이 없는 서버를 쓰세요.
    - |
      CSV 파일에 깃허브 계정과 학번이 있습니다. 내 컴퓨터에만 두세요.
---
## Use it when

Your practical exam ends with a file: students write SQL in MySQL Workbench, run it, and push the `.sql` file and a few screenshots to their repo. Opening 35 files, pasting each into Workbench and checking every table and result takes an evening, and the tenth file is checked less carefully than the first.

## How it scores a file

1. It finds the exam file in each repo by words in the SQL (the database name, a table name), preferring the folder you asked for. A file found elsewhere can lose a point, if your spec says so.
2. It runs the reference solution and records the expected results.
3. It empties the server, runs the student's file statement by statement and keeps going after an error, like Workbench does.
4. It checks the spec's items one by one.

| Check | Points when |
|---|---|
| `db` | the file created the database with that name |
| `column` | the column has the type, length, NOT NULL, key, AUTO_INCREMENT and default you list. Each one earns a share of the points. |
| `fk` | the foreign key points to the right table and column |
| `output` | one of the results the file printed matches the reference result, or the same query run on the student's own data, so one typo is not punished twice. Optional partial points for the right rows in the wrong order, or for an attempt with the right keyword. |
| `state` | a query on the tables left at the end gives the reference rows. Each matching row earns its share. |
| `view` | the view exists with the right columns (and rows) |
| `alias` | some result has a column with that name (`AS total_cash`) |
| `comment` | a comment after the problem number uses one of your words |
| `images` | how many screenshots sit next to the file |

What it forgives, because students run Workbench lines one at a time:

- **No `USE`.** The statements run in the database the file created, or in a scratch one.
- **A `DROP` left in the file** that would break everything after it is skipped.
- **A near table name** (`players` for `player`) is run as the right name, minus the points you set.

Each of these is written in the Notes column.

## The spec

```json
{"name": "Midterm practical", "solution": "midterm.sql",
 "find": {"words": ["shop_db", "product"], "folders": ["midterm"]},
 "folder": "midterm", "folder_penalty": 1,
 "main_table": "product", "table_aliases": {"product": ["products"]}, "alias_penalty": 2,
 "checks": [
   {"id": "1", "pts": 2, "type": "column", "table": "product", "column": "name",
    "need": {"type": "varchar", "len": 30, "null": false, "key": "UNI"}},
   {"id": "3", "pts": 5, "type": "output", "query": "SELECT name, price FROM product WHERE price >= 1000 ORDER BY price DESC",
    "order": true, "unordered_pts": 3, "keyword": "where", "attempt_pts": 1},
   {"id": "4", "pts": 2, "type": "state", "query": "SELECT COUNT(*) FROM product WHERE price = 600"},
   {"id": "shots", "pts": 1, "type": "images", "expect": 2}]}
```

`before: "UPDATE"` on an `output` check takes the expected result just before the first UPDATE, for results that are printed before the data changes. Several checks with the same `id` add up to one column.

## Homework mode

`homework` counts the SQL files in each repo, leaving out exam folders and anything you list:

| Rule | Why |
|---|---|
| A file needs more than 10 lines of SQL (comments do not count) | near-empty files are not homework |
| The same file twice counts once | copies in two folders |
| The most common count across the class is 100% | students who did every week set the bar, not the syllabus |
| A file uploaded more than 28 days after its week (from a week number in the path and the git history) gets `~` | late is fine, very late is half |
| 2 or more images outside the exam folders give the `ERD` mark | design weeks hand in an ERD and a relational schema |

Change the numbers with `--min-lines`, `--grace-days` and the exclude list in the script.

## Try it on the made-up repos

```
python sql_grade.py exam demo-repos demo-shop.json --prefix db-files-
```

Download [demo-shop.json]({{ '/downloads/demo-shop.json' | relative_url }}) and [demo-shop.sql]({{ '/downloads/demo-shop.sql' | relative_url }}) next to the script. The picture above comes from five made-up repos with the usual mistakes (`scripts/shot_sql.py` in the site's repository).

<!-- ko -->

## 이럴 때 쓰세요

실기 시험이 파일로 끝날 때 씁니다. 학생이 MySQL Workbench에서 SQL을 쓰고 실행한 뒤, `.sql` 파일과 스크린샷 몇 장을 저장소에 올립니다. 파일 35개를 하나씩 Workbench에 붙여넣고 테이블과 결과를 모두 확인하면 하루 저녁이 걸리고, 열 번째 파일은 첫 번째만큼 꼼꼼히 보지 못합니다.

## 채점 방법

1. 저장소마다 SQL 안의 단어(데이터베이스 이름, 테이블 이름)로 시험 파일을 찾고, 정해 준 폴더를 우선합니다. 다른 곳에서 찾은 파일은 기준 파일에 적으면 감점할 수 있습니다.
2. 모범 답안을 실행해 기대 결과를 기록합니다.
3. 서버를 비우고 학생의 파일을 한 문장씩 실행합니다. Workbench처럼 오류가 나도 계속합니다.
4. 기준 파일의 항목을 하나씩 확인합니다.

| 항목 | 점수를 받는 조건 |
|---|---|
| `db` | 그 이름의 데이터베이스를 만들었음 |
| `column` | 열의 자료형, 길이, NOT NULL, 키, AUTO_INCREMENT, 기본값이 적은 것과 같음. 각각 점수의 일부를 받음 |
| `fk` | 외래 키가 올바른 테이블과 열을 가리킴 |
| `output` | 출력한 결과 중 하나가 모범 결과와 같거나, 같은 쿼리를 학생 자신의 데이터에서 실행한 결과와 같음. 그래서 오타 하나로 두 번 감점하지 않음. 줄은 맞지만 순서가 다르거나, 올바른 키워드로 시도한 경우 부분 점수를 줄 수 있음 |
| `state` | 마지막에 남은 테이블에 대한 쿼리가 모범 결과의 줄을 냄. 맞는 줄마다 점수의 일부를 받음 |
| `view` | 뷰가 있고 열(과 줄)이 맞음 |
| `alias` | 결과에 그 이름의 열이 있음(`AS total_cash`) |
| `comment` | 문제 번호 뒤의 주석에 정해 둔 단어가 있음 |
| `images` | 파일 옆에 있는 스크린샷 수 |

학생은 Workbench에서 한 줄씩 실행하므로 다음은 봐줍니다.

- **`USE`가 없음.** 파일이 만든 데이터베이스나 임시 데이터베이스에서 실행합니다.
- **파일에 남은 `DROP`** 이 그 뒤를 모두 망가뜨리면 건너뜁니다.
- **비슷한 테이블 이름**(`player` 대신 `players`)은 올바른 이름으로 실행하고 정한 만큼 감점합니다.

모두 Notes 열에 적습니다.

## 기준 파일 {#ko-spec}

```json
{"name": "Midterm practical", "solution": "midterm.sql",
 "find": {"words": ["shop_db", "product"], "folders": ["midterm"]},
 "folder": "midterm", "folder_penalty": 1,
 "main_table": "product", "table_aliases": {"product": ["products"]}, "alias_penalty": 2,
 "checks": [
   {"id": "1", "pts": 2, "type": "column", "table": "product", "column": "name",
    "need": {"type": "varchar", "len": 30, "null": false, "key": "UNI"}},
   {"id": "3", "pts": 5, "type": "output", "query": "SELECT name, price FROM product WHERE price >= 1000 ORDER BY price DESC",
    "order": true, "unordered_pts": 3, "keyword": "where", "attempt_pts": 1},
   {"id": "4", "pts": 2, "type": "state", "query": "SELECT COUNT(*) FROM product WHERE price = 600"},
   {"id": "shots", "pts": 1, "type": "images", "expect": 2}]}
```

`output` 항목의 `before: "UPDATE"`는 첫 UPDATE 직전의 결과를 기대 결과로 씁니다. 데이터를 바꾸기 전에 출력하는 문제에 쓰세요. `id`가 같은 항목은 한 열로 합산합니다.

## 과제 모드

`homework`는 시험 폴더와 지정한 폴더를 빼고 저장소마다 SQL 파일을 셉니다.

| 규칙 | 이유 |
|---|---|
| SQL이 10줄보다 많아야 함(주석 제외) | 거의 빈 파일은 과제가 아님 |
| 같은 파일이 두 개면 한 번만 셈 | 폴더 두 곳의 사본 |
| 반에서 가장 흔한 개수가 100% | 기준은 강의계획서가 아니라 매주 한 학생 |
| 해당 주보다 28일 넘게 늦게 올린 파일은 `~`(경로의 주차 번호와 git 기록으로 판단) | 늦어도 괜찮지만 아주 늦으면 절반 |
| 시험 폴더 밖에 그림이 2개 이상이면 `ERD` 표시 | 설계 주에는 ERD와 관계 스키마를 냄 |

숫자는 `--min-lines`, `--grace-days`와 스크립트의 제외 목록으로 바꾸세요.

## 가상 저장소로 시험해 보기

```
python sql_grade.py exam demo-repos demo-shop.json --prefix db-files-
```

[demo-shop.json]({{ '/downloads/demo-shop.json' | relative_url }})과 [demo-shop.sql]({{ '/downloads/demo-shop.sql' | relative_url }})을 스크립트 옆에 내려받으세요. 위 그림은 흔한 실수가 있는 가상 저장소 5개의 결과입니다(사이트 저장소의 `scripts/shot_sql.py`).
