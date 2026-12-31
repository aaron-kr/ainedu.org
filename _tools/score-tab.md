---
title: "Score tab"
title_ko: "점수 탭"
summary: "Puts per-student scores for individual work (a literature review, a paper, a talk) into a tab of the final sheet, with weights you can change, and links the FINAL tab's project column to it."
summary_ko: "개인 과제 점수(문헌 검토, 논문, 발표)를 가중치를 바꿀 수 있는 최종 성적 시트의 탭으로 넣고, FINAL 탭의 프로젝트 열과 연결합니다."
order: 350
visible: false
level: 3
group: attendance
when: [final]
uses: [excel]
shot: score-tab
shot_alt: "Score tab with seven made-up students: weights 30, 40 and 30 for a literature review, a paper and a talk, project scores coloured green, yellow or orange, and missing parts in red."
shot_kind: illustration
status: ready
file: score_tab.py
needs: |
  Python 3 and `pip install openpyxl`. A [final sheet](~/tools/final-sheet/) already built.
howto:
  - |
    Download `score_tab.py` (button above).
  - |
    Make `scores.csv` with a column `id` (student number) and one column per scored part, out of any full marks. Optional: `<part>_note` columns for your notes and a `flag` column for "contact this student".
  - |
    Run it, naming each part as `Label:column:full marks:weight`:

    ```
    python score_tab.py FINAL_attendance_Research.xlsx scores.csv --tab Research \
        --parts "Lit review 1:lr1:100:20,Lit review 2:lr2:100:20,Paper:paper:100:40,Talk:talk:20:20"
    ```

    Add `"project": {"tab": "Research"}` to the class's `final` settings so a rebuild keeps reading it.
howto_out: |
  A tab (here **Research**) at the bottom of the final sheet, and the FINAL tab's Proj column filled from it. The file is backed up first.
limits:
  - "It only moves your scores into the sheet; the scoring is yours."
  - "Students missing from the CSV get an empty row and the \"parts missing\" count, not a zero."
ko:
  shot_alt: |-
    가상 학생 7명의 점수 탭. 문헌 검토, 논문, 발표의 가중치 30, 40, 30과 초록·노랑·주황으로 표시한 프로젝트 점수, 빨간색 빈 항목이 있습니다.
  needs: |
    Python 3와 `pip install openpyxl`. 이미 만든 [최종 성적 시트](~/tools/final-sheet/).
  howto_out: |
    최종 성적 시트 아래쪽의 탭(여기서는 **Research**)과, 그 탭에서 채운 FINAL 탭의 Proj 열. 파일은 먼저 백업합니다.
  howto:
    - |
      `score_tab.py`를 내려받으세요(위 버튼).
    - |
      `scores.csv`를 만드세요. `id`(학번) 열과, 점수를 매긴 항목마다 열이 하나씩 있으면 됩니다(만점은 자유). 선택: 메모용 `<항목>_note` 열, "이 학생에게 연락"용 `flag` 열.
    - |
      항목마다 `이름:열:만점:가중치` 형식으로 적어 실행하세요.

      ```
      python score_tab.py FINAL_attendance_Research.xlsx scores.csv --tab Research \
          --parts "Lit review 1:lr1:100:20,Lit review 2:lr2:100:20,Paper:paper:100:40,Talk:talk:20:20"
      ```

      수업의 `final` 설정에 `"project": {"tab": "Research"}`를 더하면 다시 만들어도 이 탭을 읽습니다.
  limits:
    - |
      점수를 시트로 옮기기만 합니다. 채점은 교사가 합니다.
    - |
      CSV에 없는 학생은 0점이 아니라 빈 줄과 "parts missing" 개수로 나옵니다.
---
## Use it when

The project points are not a team project but individual work you scored yourself, part by part. You want the parts, your notes and the weights visible in the workbook, and the total to follow when you change a score.

## What the tab holds

| Column | What |
|---|---|
| ID, Name, Account | the student, from the FINAL tab |
| Check | your `flag` (red): no repository, ask for the paper… |
| Parts given / missing | how many parts have a score |
| Project score | Σ (score ÷ full marks × weight) ÷ Σ weights × 100 |
| one column per part | your scores (red when 0 or missing), then the note columns |

Row 2 holds the weights (yellow, edit them) and row 3 the full marks. Run it again with a new CSV: cells you typed in the tab stay, unless you add `--refresh`.

<!-- ko -->

## 이럴 때 쓰세요

프로젝트 점수가 팀 프로젝트가 아니라 항목별로 직접 채점한 개인 과제일 때 씁니다. 항목별 점수, 메모, 가중치가 엑셀 파일에 보이고, 점수를 바꾸면 합계도 따라 바뀌기를 바랄 때입니다.

## 탭의 내용

| 열 | 내용 |
|---|---|
| ID, Name, Account | FINAL 탭의 학생 |
| Check | 내가 쓴 `flag`(빨강): 저장소 없음, 논문 요청 … |
| Parts given / missing | 점수가 있는 항목 수와 없는 항목 수 |
| Project score | Σ(점수 ÷ 만점 × 가중치) ÷ Σ가중치 × 100 |
| 항목마다 한 열 | 점수(0이거나 없으면 빨강), 이어서 메모 열 |

2행은 가중치(노랑, 수정 가능), 3행은 만점입니다. 새 CSV로 다시 실행해도 탭에 직접 입력한 셀은 남습니다. `--refresh`를 붙이면 새로 씁니다.
