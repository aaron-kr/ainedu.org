---
title: "Forms homework check"
title_ko: "구글 설문 과제 확인"
summary: "Turn a term of Google Forms quiz responses into one completion table by student number: submitted, half credit, or nothing, ready to paste into the gradebook."
summary_ko: "한 학기 동안 받은 구글 설문 퀴즈 응답을 학번별 완료 표로 정리합니다. 제출, 절반, 미제출로 표시해 성적표에 바로 붙여 넣을 수 있습니다."
order: 110
visible: false
level: 3
group: classroom
when: [weekly, final]
uses: [forms, excel]
status: ready
shot: forms-homework-check
shot_alt: "A completion table for eight made-up students and three quizzes: mostly o, three ~ for a low last score or a month-late first submission, and one student with nothing."
file: forms_homework_check.py
limits:
  - "Due dates are guessed from when most students submitted. Put the real dates in quiz_settings.csv, or the month-late rule is only approximate."
  - "The maximum score is the number of question columns. A quiz with ungraded questions needs its max_points corrected."
  - "A close student number (one digit wrong, two swapped) or a close name is accepted only when exactly one student fits, and is listed for you to check."
  - "The marks file holds student numbers and names. Keep it on your computer."
needs: |
  Python 3 and `pip install openpyxl`.
howto:
  - |
    **Download each quiz's responses** into one folder: Forms → Responses → the Sheets icon → File → Download → `.xlsx`.
  - |
    Put your attendance export (`attendance_<anything>.csv`, columns `id` and `name`) in the folder **above** it, or name it with `--roster`.
  - |
    Download `forms_homework_check.py` (button above) and run:

    ```
    python forms_homework_check.py "Homework Quiz Results" --since 2026-09-01
    ```
  - |
    Open `homework_marks.csv` and paste it into your gradebook. Check `homework_notes.csv` for the reasons behind each `~`.
  - |
    Type the right 학번 for unmatched rows in `id_fixes.csv`, and the real due dates in `quiz_settings.csv`, then run again. Both are kept for every later run.
howto_out: |
  Four CSV files in the responses folder: `homework_marks.csv`, `homework_notes.csv`, `id_fixes.csv` and `quiz_settings.csv`.
run_stats:
  - { n: "2", label: "classes" }
  - { n: "90", label: "students" }
  - { n: "14", label: "quizzes" }
  - { n: "1", label: "second each" }
run_note: "One real term, December 2026. About 1 in 20 submissions needed a 학번 fixed by hand."
ko:
  shot_alt: |-
    가상 학생 8명과 퀴즈 3개의 완료 표. 대부분 o이고, 마지막 점수가 낮거나 첫 제출이 한 달 늦은 ~가 3개, 아무것도 내지 않은 학생이 1명 있습니다.
  run_note: |-
    2026년 12월, 실제 한 학기. 제출 20건 중 1건 정도는 학번을 손으로 고쳐야 했습니다.
  run_labels:
    - "수업"
    - "학생"
    - "퀴즈"
    - "초씩"
  needs: |
    Python 3와 `pip install openpyxl`.
  howto_out: |
    응답 폴더에 CSV 네 개: `homework_marks.csv`, `homework_notes.csv`, `id_fixes.csv`, `quiz_settings.csv`.
  howto:
    - |
      **퀴즈마다 응답을 내려받아** 한 폴더에 모으세요. 설문지 → 응답 → 시트 아이콘 → 파일 → 다운로드 → `.xlsx`.
    - |
      출석 파일(`attendance_<이름>.csv`, `id`와 `name` 열)을 그 **위** 폴더에 두거나 `--roster`로 지정하세요.
    - |
      `forms_homework_check.py`를 내려받아(위 버튼) 실행하세요.

      ```
      python forms_homework_check.py "Homework Quiz Results" --since 2026-09-01
      ```
    - |
      `homework_marks.csv`를 열어 성적표에 붙여넣으세요. `~`의 이유는 `homework_notes.csv`에 있습니다.
    - |
      맞지 않은 줄의 올바른 학번을 `id_fixes.csv`에, 실제 마감일을 `quiz_settings.csv`에 입력하고 다시 실행하세요. 둘 다 다음 실행에도 남습니다.
  limits:
    - |
      마감일은 학생 대부분이 제출한 때로 추측합니다. quiz_settings.csv에 실제 날짜를 넣지 않으면 한 달 지각 규칙은 대략적입니다.
    - |
      만점은 문항 열의 개수입니다. 채점하지 않는 문항이 있는 퀴즈는 max_points를 고치세요.
    - |
      비슷한 학번(한 자리 오타, 두 자리 뒤바뀜)이나 비슷한 이름은 맞는 학생이 정확히 한 명일 때만 받아들이고, 확인할 수 있게 목록에 넣습니다.
    - |
      결과 파일에 학번과 이름이 있습니다. 내 컴퓨터에만 두세요.
---
## Use it when

Your homework is a Google Forms quiz used as a study guide. The score barely matters; what you grade is whether each student did it. The responses sit in one spreadsheet per quiz, with typos in the student numbers and submissions from earlier terms mixed in.

## What you get

`homework_marks.csv` has one row per student in roster order and one column per quiz:

| Mark | Meaning | Points |
|---|---|---|
| `o` | submitted | 2 |
| `~` | the last submission scored half or less, or the first came 30+ days after the due date | 1 |
| `\` | nothing submitted | 0 |

`homework_notes.csv` says why each `~` was given and lists submissions that matched no one and students who submitted nothing at all. `id_fixes.csv` lists what each unmatched student typed, with an empty `id` column for you to fill in.

## Change the rules

`--since` drops earlier terms, `--late-days 30` sets "a month late", `--half 0.5` sets the low-score line.

<!-- ko -->

## 이럴 때 쓰세요

과제가 학습 안내용 구글 설문 퀴즈일 때 씁니다. 점수는 거의 중요하지 않고, 학생이 했는지를 평가합니다. 응답은 퀴즈마다 시트가 따로 있고, 학번 오타와 지난 학기 제출이 섞여 있습니다.

## 결과물

`homework_marks.csv`에는 명단 순서대로 학생마다 한 줄, 퀴즈마다 한 열이 있습니다.

| 표시 | 뜻 | 점수 |
|---|---|---|
| `o` | 제출함 | 2 |
| `~` | 마지막 제출이 절반 이하 점수이거나, 첫 제출이 마감 30일 이상 뒤 | 1 |
| `\` | 제출 없음 | 0 |

`homework_notes.csv`에는 `~`마다 이유가 있고, 누구와도 맞지 않은 제출과 아무것도 내지 않은 학생이 나옵니다. `id_fixes.csv`에는 맞지 않은 학생이 입력한 내용과 직접 채울 빈 `id` 열이 있습니다.

## 규칙 바꾸기

`--since`는 지난 학기 응답을 빼고, `--late-days 30`은 "한 달 지각"의 기준을, `--half 0.5`는 낮은 점수의 기준을 정합니다.
