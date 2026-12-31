---
title: "Notebook homework check"
title_ko: "노트북 과제 확인"
summary: "For homework handed in as Jupyter notebooks: was each one run, did the student type anything, and when. One mark per student and assignment, ready for the gradebook."
summary_ko: "주피터 노트북으로 낸 과제를 확인합니다. 실행했는지, 직접 입력한 것이 있는지, 언제 했는지를 보고 학생·과제마다 표시를 하나씩 정해 성적표에 바로 붙여 넣을 수 있게 합니다."
order: 200
visible: false
level: 3
group: homework
when: [weekly, final]
uses: [ipynb]
status: ready
shot: ipynb-homework-check
shot_alt: "A marks table for eight made-up students and two notebook assignments: most o, four ~ (ran 3 of 8 cells, no answers, the same Colab run as another notebook) and two students with nothing."
file: ipynb_homework_check.py
run_stats:
  - { n: "614", label: "notebooks" }
  - { n: "31", label: "students" }
  - { n: "11", label: "assignments" }
  - { n: "70", label: "seconds" }
run_note: "One real class: a term of GitHub Classroom repos, December 2026. Reading each repo's git history takes most of the time; a class of Google Classroom files (384 notebooks) took 3 seconds."
needs: |
  Python 3. Nothing else to install (Git, if the notebooks come from GitHub repos).
howto:
  - |
    Get the notebooks into one folder, one sub-folder per assignment: download the repos with GitHub Classroom, run the [Google Classroom collector](~/tools/google-classroom-collector/) with `"save_files": true`, or download the Classroom folder from Google Drive.
  - |
    Optional: put your own copies of the notebooks in a folder (or keep Drive's `[Template]` files). Then *typed* means "different from yours". Without them, a cell most students share counts as yours.
  - |
    Download `ipynb_homework_check.py` (button above) and run it on the class folder. Your attendance export (`attendance_*.csv`) in or above the folder puts the rows in roster order:

    ```
    python ipynb_homework_check.py "Data Science (AM)"
    python ipynb_homework_check.py "Info Theory" --answers
    ```
  - |
    Open `ipynb_marks.csv` and paste the columns into your gradebook. `ipynb_notes.csv` says why each `~`, `|` and `\` was given.
  - |
    Check `ipynb_settings.csv`: the due dates are guesses, team projects start as `skip`. Type the 학번 for unmatched GitHub usernames and names in `account_fixes.csv`. Run again: both are kept.
howto_out: |
  Four CSV files in the class folder: `ipynb_marks.csv`, `ipynb_notes.csv`, `ipynb_settings.csv` and `account_fixes.csv`.
limits:
  - "Run means the cell has an execution count or an output. A student who ran the notebook and then cleared the outputs looks the same as one who never ran it, unless the README links to a Drive copy with outputs (listed to check by hand)."
  - "It cannot read Google Classroom comments: the Classroom API does not offer them. If students answered there, `need_answers` should be `no` for that assignment."
  - "Typed cells are found by comparing students. Two students who handed in the same answer text both look untyped there; give the originals to avoid this."
  - "Without Colab run times, a git commit date or the collector's turn-in time, it cannot tell when the work was done."
  - "The CSV files hold names and student numbers. Keep them on your computer."
ko:
  shot_alt: |-
    가상 학생 8명과 노트북 과제 2개의 표. 대부분 o이고, ~가 4개(셀 8개 중 3개만 실행, 답 없음, 다른 노트북과 같은 Colab 실행), 아무것도 없는 학생이 2명입니다.
  run_note: |-
    2026년 12월, 실제 수업 하나: 한 학기 GitHub Classroom 저장소. 시간은 대부분 git 기록을 읽는 데 듭니다. 구글 클래스룸 파일로 받은 수업(노트북 384개)은 3초 걸렸습니다.
  run_labels:
    - "노트북"
    - "학생"
    - "과제"
    - "초"
  needs: |
    Python 3. 더 설치할 것은 없습니다(깃허브 저장소의 노트북이면 Git).
  howto_out: |
    수업 폴더에 CSV 네 개: `ipynb_marks.csv`, `ipynb_notes.csv`, `ipynb_settings.csv`, `account_fixes.csv`.
  howto:
    - |
      노트북을 한 폴더에, 과제마다 하위 폴더 하나로 모으세요. GitHub Classroom으로 저장소를 받거나, [구글 클래스룸 수집기](~/tools/google-classroom-collector/)를 `"save_files": true`로 실행하거나, 구글 드라이브에서 클래스룸 폴더를 내려받으면 됩니다.
    - |
      선택: 내 노트북 원본을 한 폴더에 두세요(드라이브의 `[Template]` 파일도 됩니다). 그러면 *입력함*은 "원본과 다름"을 뜻합니다. 원본이 없으면 학생 대부분이 똑같이 가진 셀을 원본으로 봅니다.
    - |
      `ipynb_homework_check.py`를 내려받아(위 버튼) 수업 폴더에 실행하세요. 출석 파일(`attendance_*.csv`)이 그 폴더나 위 폴더에 있으면 명단 순서대로 나옵니다.

      ```
      python ipynb_homework_check.py "Data Science (AM)"
      python ipynb_homework_check.py "Info Theory" --answers
      ```
    - |
      `ipynb_marks.csv`를 열어 열을 성적표에 붙여넣으세요. `~`, `|`, `\`의 이유는 `ipynb_notes.csv`에 있습니다.
    - |
      `ipynb_settings.csv`를 확인하세요. 마감일은 추측이고, 팀 프로젝트는 처음에 `skip`입니다. 맞지 않은 깃허브 아이디와 이름의 학번은 `account_fixes.csv`에 입력하세요. 다시 실행해도 둘 다 남습니다.
  limits:
    - |
      실행했다는 것은 셀에 실행 번호나 출력이 있다는 뜻입니다. 실행한 뒤 출력을 지운 학생은 실행하지 않은 학생과 똑같이 보입니다. README에 출력이 있는 드라이브 사본 링크가 있으면 직접 확인할 목록에 넣습니다.
    - |
      구글 클래스룸 댓글은 읽지 못합니다. Classroom API가 제공하지 않습니다. 학생이 댓글로 답했다면 그 과제의 `need_answers`를 `no`로 두세요.
    - |
      입력한 셀은 학생끼리 비교해 찾습니다. 같은 답을 낸 두 학생은 둘 다 입력하지 않은 것처럼 보입니다. 원본을 주면 피할 수 있습니다.
    - |
      Colab 실행 시각, git 커밋 날짜, 수집기의 제출 시각이 모두 없으면 언제 했는지 알 수 없습니다.
    - |
      CSV 파일에 이름과 학번이 있습니다. 내 컴퓨터에만 두세요.
---
## Use it when

Your homework is a notebook that explains a concept, and the grade is for doing it: running the code, trying things, answering the questions at the end. Opening 300 notebooks to see whether the cells have outputs takes an evening. Checking when each one was run takes longer.

## What you get

| Mark | Meaning | Points |
|---|---|---|
| `o` | ran at least half the code cells (and answered, if the assignment needs answers) | 2 |
| `~` | ran less than half; no answers after the questions; the same Colab run times as another student's notebook; or run or handed in 30+ days after the due date | 1 |
| `|` | the notebook is there (the repo was accepted) but nothing was run and nothing typed | 0 here; the final sheet gives it a setting (0.5 by default) |
| `\` | no notebook at all | 0 |

What it forgives, because it happens in every class:

- **Errors.** Colab's *Run all* stops at the first error, often an old library. The notebook counts as run up to that cell.
- **Copies.** The untouched original next to the student's run copy, or `Copy of …`: only the best-run copy counts.
- **Deleted exercises.** Only the cells that are there are counted.
- **Big files.** A notebook too large for GitHub, linked from the README instead, counts as handed in and is listed for you to check.

## How it knows

| Question | Where the answer comes from |
|---|---|
| Who | a 학번 in the file or folder name; the GitHub username in the repo name (matched with `scores.csv` or `account_fixes.csv`); a name before ` - ` in Drive downloads |
| Was it run | each code cell's execution count and outputs |
| What was typed | cells that differ from your original, or from what most students share |
| Answers | typed cells at or after the last *Questions / 문제 / 연습문제* heading in the second half of the notebook |
| When | Colab's saved run time for each cell; the student's last git commit; the turn-in time saved by the Classroom collector |

## Settings file

`ipynb_settings.csv`, one row per assignment:

| Column | Meaning |
|---|---|
| `skip` | `yes` to leave the assignment out (team projects start as `yes`) |
| `due_date` | the due date; a guess at first (the day three quarters of the students had started), marked in `due_date_guessed` |
| `min_run` | share of code cells that must have been run (default `0.5`; `0.25` for "some effort is enough") |
| `need_answers` | `yes` if the questions must be answered in the notebook |

Command-line options set the defaults: `--min-run`, `--answers`, `--late-days 30`, `--late-after 2026-12-07` (anything after this day is late), `--originals <folder>`, `--roster <csv>`.

<!-- ko -->

## 이럴 때 쓰세요

과제가 개념을 설명하는 노트북이고, 점수는 해 보았는지에 줍니다. 코드를 실행하고, 이것저것 바꿔 보고, 마지막 질문에 답하는 것입니다. 노트북 300개를 열어 셀에 출력이 있는지 보는 데 하루 저녁이 걸리고, 언제 실행했는지까지 보면 더 걸립니다.

## 결과물

| 표시 | 뜻 | 점수 |
|---|---|---|
| `o` | 코드 셀의 절반 이상을 실행함(답이 필요한 과제면 답도 있음) | 2 |
| `~` | 절반 미만 실행, 질문 뒤에 답이 없음, 다른 학생의 노트북과 Colab 실행 시각이 같음, 또는 마감 30일 이상 뒤에 실행하거나 제출 | 1 |
| `|` | 노트북은 있지만(저장소를 받음) 실행도 입력도 없음 | 여기서는 0, 최종 성적 시트에서 설정(기본 0.5) |
| `\` | 노트북이 아예 없음 | 0 |

어느 수업에서나 생기는 일은 봐줍니다.

- **오류.** Colab의 *모두 실행*은 첫 오류에서 멈춥니다. 오래된 라이브러리가 흔한 원인입니다. 그 셀까지 실행한 것으로 봅니다.
- **사본.** 손대지 않은 원본이 실행한 사본 옆에 있거나 `Copy of …`가 있으면 가장 많이 실행한 것만 셉니다.
- **지운 연습 문제.** 남아 있는 셀만 셉니다.
- **큰 파일.** 깃허브에 올리기엔 커서 README에 링크만 둔 노트북은 제출로 인정하고, 확인할 목록에 넣습니다.

## 어떻게 아는가

| 질문 | 근거 |
|---|---|
| 누구인가 | 파일이나 폴더 이름의 학번, 저장소 이름의 깃허브 아이디(`scores.csv`나 `account_fixes.csv`로 맞춤), 드라이브 파일에서 ` - ` 앞의 이름 |
| 실행했는가 | 코드 셀마다 실행 번호와 출력 |
| 무엇을 입력했는가 | 원본과 다르거나 대부분의 학생과 다른 셀 |
| 답 | 노트북 뒤쪽 절반의 마지막 *Questions / 문제 / 연습문제* 제목부터 입력한 셀 |
| 언제 | Colab이 셀마다 저장한 실행 시각, 학생의 마지막 git 커밋, 클래스룸 수집기가 저장한 제출 시각 |

## 설정 파일

`ipynb_settings.csv`에 과제마다 한 줄씩 있습니다.

| 열 | 뜻 |
|---|---|
| `skip` | `yes`면 그 과제를 뺌(팀 프로젝트는 처음부터 `yes`) |
| `due_date` | 마감일. 처음에는 추측값(학생 4분의 3이 시작한 날)이며 `due_date_guessed`에 표시 |
| `min_run` | 실행해야 하는 코드 셀 비율(기본 `0.5`, "조금만 해도 충분"이면 `0.25`) |
| `need_answers` | 노트북에 답을 써야 하면 `yes` |

기본값은 명령 옵션으로 정합니다: `--min-run`, `--answers`, `--late-days 30`, `--late-after 2026-12-07`(이날 뒤는 모두 지각), `--originals <폴더>`, `--roster <csv>`.
