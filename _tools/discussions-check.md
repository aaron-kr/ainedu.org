---
title: "Discussions check"
title_ko: "GitHub 토론 과제 점검"
summary: "Marks weekly GitHub Discussions homework for each student: a reflection with the parts you ask for, and replies to classmates. One mark per week, in the same o / ~ / \\ form the final sheet reads."
summary_ko: "GitHub Discussions 주간 과제를 학생별로 점검합니다: 요구한 요소를 갖춘 성찰 글과 동료 댓글. 주마다 최종 성적 시트가 읽는 o / ~ / \\ 표시 하나를 줍니다."
order: 180
visible: false
level: 3
group: repos
when: [weekly, final]
uses: [github]
shot: discussions-check
shot_alt: "Discussions marks for seven made-up students over six weeks (week 1 optional), with o, ~ and \\ per week, replies, reply weeks and a 1 or 2 point bonus."
shot_kind: illustration
status: ready
file: discussions_check.py
run_stats:
  - { n: "8", label: "weekly threads" }
  - { n: "24", label: "students" }
  - { n: "115", label: "reflections" }
run_note: "One real research-methods class, December 2026. Most reflections had the parts; most missing marks were missing replies, not missing posts."
needs: |
  Python 3, `pip install openpyxl`, and the GitHub CLI (`gh`) signed in with access to the repository.
howto:
  - |
    Download `discussions_check.py` and `teachers.py` (buttons above) into one folder.
  - |
    Make a roster CSV (or xlsx) with the student number and the GitHub account; several accounts for one student go in one cell, separated by spaces.
  - |
    Run it:

    ```
    python discussions_check.py --repo your-org/your-course --roster roster.csv --out discussions.xlsx
    ```

    Options: `--category "Weekly reflections"` (only one category), `--min-replies 1` (default 2), `--min-parts 0` (default 3: any reflection counts), `--optional '^Week 1\b'` (a bonus week: blank instead of `\`), `--skip 'welcome|announcement'`, `--json saved.json` (read a saved download instead of GitHub), `--reply-bonus "1:1,4:2" --bonus-csv reply_bonus.csv` (replies as bonus points, below).
howto_out: |
  `discussions.xlsx` with a **Discussions** tab (one row per student, one column per weekly thread, notes) and a **How marked** tab. The screen shows counts only.
limits:
  - "It checks that the parts are there, not that they are good. Read a few before you trust the marks."
  - "The parts are found by words and patterns (a DOI or link, \"I didn't know\", a question mark). A reflection written very differently can miss a part; change the mark by hand."
  - "Only threads in the repository are read. Work posted elsewhere is not seen."
  - "Your own accounts (teachers.py) are never counted."
ko:
  shot_alt: |-
    가상 학생 7명의 6주간 토론 표시(1주차는 선택). 주별 o, ~, \와 댓글 수, 댓글을 단 주, 1점 또는 2점 보너스가 있습니다.
  run_note: |-
    2026년 12월, 실제 연구방법론 수업. 성찰 글은 대부분 필요한 요소를 갖췄고, 빠진 점수는 대개 글이 아니라 댓글이 없어서였습니다.
  run_labels:
    - "주별 토론"
    - "학생"
    - "성찰 글"
  needs: |
    Python 3, `pip install openpyxl`, 그리고 저장소에 접근할 수 있는 계정으로 로그인한 GitHub CLI(`gh`).
  howto_out: |
    `discussions.xlsx`. **Discussions** 탭(학생마다 한 줄, 주별 토론마다 한 열, 메모)과 **How marked** 탭이 있습니다. 화면에는 개수만 나옵니다.
  howto:
    - |
      `discussions_check.py`와 `teachers.py`를 한 폴더에 내려받으세요(위 버튼).
    - |
      학번과 깃허브 계정이 있는 명단 CSV(또는 xlsx)를 만드세요. 한 학생의 계정이 여러 개면 한 칸에 띄어쓰기로 구분해 적습니다.
    - |
      실행하세요.

      ```
      python discussions_check.py --repo your-org/your-course --roster roster.csv --out discussions.xlsx
      ```

      옵션: `--category "Weekly reflections"`(한 카테고리만), `--min-replies 1`(기본 2), `--min-parts 0`(기본 3, 0이면 어떤 성찰 글이든 인정), `--optional '^Week 1\b'`(보너스 주: `\` 대신 빈칸), `--skip 'welcome|announcement'`, `--json saved.json`(깃허브 대신 저장해 둔 파일 읽기), `--reply-bonus "1:1,4:2" --bonus-csv reply_bonus.csv`(댓글을 보너스 점수로, 아래 참고).
  limits:
    - |
      요소가 있는지만 확인하며 잘 썼는지는 보지 않습니다. 결과를 믿기 전에 몇 개를 직접 읽어 보세요.
    - |
      요소는 단어와 패턴(DOI나 링크, "몰랐다", 물음표)으로 찾습니다. 아주 다르게 쓴 글은 놓칠 수 있으니 직접 고치세요.
    - |
      저장소 안의 토론만 읽습니다. 다른 곳에 올린 글은 보지 못합니다.
    - |
      교사 계정(teachers.py)은 세지 않습니다.
---
## Use it when

Each week, students post a reflection in the course repository's Discussions and reply to two classmates. At the end of term you need one mark per week per student, and clicking through eight threads of thirty posts is slow.

## How it marks

Each top-level thread is one week. For each student:

| Mark | When |
|---|---|
| `o` | a reflection with at least 3 of the 4 parts (a citation, a summary, something new to them, a question) **and** at least `--min-replies` replies (default 2) to classmates' posts in that thread |
| `~` | they posted something (a thin reflection, or replies without enough) |
| `\` | nothing in that thread (a blank for an `--optional` week) |

**Posting as the whole requirement, replies as a bonus.** With `--min-replies 0 --min-parts 0`, a posted reflection is `o`. Add `--reply-bonus "1:1,4:2"` and a student who replied to a classmate in at least one week gets 1 point, from four weeks 2 points; `--bonus-csv` writes them as `id, points, note` for the [final sheet](~/tools/final-sheet/)'s Extra column. We switched to this when the 2-replies rule turned out to be what most students skipped: 97 of 115 reflections were complete, but only 27 weeks met the reply rule.

A line about AI use is counted on its own and noted. Posts after the thread's end date (read from the title, such as "10/1–10/7") are noted as late, not marked down. Rows from several accounts of one student are merged.

The marks file goes straight into the [final sheet](~/tools/final-sheet/) as a homework file.

<!-- ko -->

## 이럴 때 쓰세요

학생이 매주 수업 저장소의 Discussions에 성찰 글을 올리고 동료 두 명에게 댓글을 답니다. 학기 말에는 학생마다 주별 표시가 하나씩 필요한데, 글 30개짜리 토론 8개를 하나씩 여는 일은 오래 걸립니다.

## 표시 방법

맨 위 토론 하나가 한 주입니다. 학생마다:

| 표시 | 조건 |
|---|---|
| `o` | 네 요소(인용, 요약, 새로 알게 된 것, 질문) 중 3개 이상이 있는 성찰 글 **그리고** 같은 토론에서 동료 글에 단 댓글이 `--min-replies`개(기본 2개) 이상 |
| `~` | 무언가 올림(부족한 성찰 글, 또는 부족한 댓글) |
| `\` | 그 토론에 아무것도 없음(`--optional` 주는 빈칸) |

**글만 필수로 하고 댓글은 보너스로.** `--min-replies 0 --min-parts 0`이면 성찰 글을 올리기만 해도 `o`입니다. `--reply-bonus "1:1,4:2"`를 더하면 한 주 이상 댓글을 단 학생은 1점, 4주 이상이면 2점을 받습니다. `--bonus-csv`는 이를 `id, points, note`로 저장해 [최종 성적 시트](~/tools/final-sheet/)의 Extra 열에 쓰게 합니다. 댓글 2개 규칙을 대부분의 학생이 지키지 않아 이 방식으로 바꾸었습니다. 성찰 글은 115개 중 97개가 완전했지만, 댓글 규칙을 채운 경우는 27번뿐이었습니다.

AI 사용을 밝힌 줄은 따로 세어 메모합니다. 제목에 적힌 마감일("10/1–10/7" 등) 뒤에 올린 글은 지각으로 메모할 뿐 깎지 않습니다. 한 학생의 여러 계정은 한 줄로 합칩니다.

결과 파일은 과제 파일로 [최종 성적 시트](~/tools/final-sheet/)에 바로 넣을 수 있습니다.
