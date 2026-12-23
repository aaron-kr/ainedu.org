---
title: "Score tab"
title_ko: "점수 탭"
summary: "Puts per-student scores for individual work (a literature review, a paper, a talk) into a tab of the final sheet, with weights you can change, and links the FINAL tab's project column to it."
summary_ko: "개인 과제 점수(문헌 검토, 논문, 발표)를 가중치를 바꿀 수 있는 최종 성적 시트의 탭으로 넣고, FINAL 탭의 프로젝트 열과 연결합니다."
order: 3.6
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
