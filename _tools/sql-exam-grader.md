---
title: "SQL exam grader"
title_ko: "SQL 실기 채점"
summary: "Runs each student's exam SQL file on a throwaway local MySQL server and scores it against your reference solution: the tables it built, the results it printed, the rows left at the end. It also counts weekly SQL homework."
summary_ko: "학생의 실기 SQL 파일을 내 컴퓨터의 임시 MySQL 서버에서 실행하고, 만든 테이블과 출력한 결과, 마지막에 남은 데이터를 모범 답안과 비교해 채점합니다. 주별 SQL 과제 개수도 셉니다."
order: 14.5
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
