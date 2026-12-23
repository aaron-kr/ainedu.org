---
title: "Grade check"
title_ko: "성적 분포 점검"
summary: "Looks at each class's grades before you submit them: the spread, a histogram, the letter grades against the usual relative-grading limits, tests where too many students hit the top, and the students whose test scores are far above their own attendance and homework."
summary_ko: "성적 제출 전에 반별 성적을 점검합니다: 분포와 히스토그램, 상대평가 비율, 만점자가 너무 많은 시험, 그리고 출석·과제에 비해 시험 점수만 크게 높은 학생을 보여 줍니다."
order: 14.7
group: exams
when: [final, end]
uses: [excel]
status: ready
shot: grade-check
shot_alt: "A made-up class of 32: a histogram of totals, the mean, median, spread and letter grades, and a table of two students to look at again, one with a 98% midterm while missing 27% of classes, the other far above their own homework on the final."
file: grade_check.py
run_stats:
  - { n: "9", label: "classes" }
  - { n: "270", label: "students" }
  - { n: "36", label: "students to look at" }
run_note: "One real term, December 2026, on the nine final sheets. It found the class where 44% got an A, and the tests where 40% or more scored 95%."
needs: |
  Python 3 and `pip install openpyxl`. For final sheets: Excel (Windows) or LibreOffice, to calculate the formulas in a copy.
howto:
  - |
    Download `grade_check.py` (button above).
  - |
    Run it on the folder with your [final sheets](~/tools/final-sheet/), or on any table of scores:

    ```
    python grade_check.py "path/to/semester"
    python grade_check.py scores.csv --total Total --tests Mid,Fin --abs Abs --hours 45 --hw HW --att Att
    ```

    In a CSV, scores are out of 100 and `--hours` is the number of class hours, for the absence share.
  - |
    Read the summary on the screen (counts only), then open the report: `grade_check_<date>.md` and `.csv` in `~/ainedu-private/out/grade_check/` (or `--out FOLDER`).
howto_out: |
  A Markdown report per run (histogram, letter grades, notes and the table of students to look at, by student number) and the same table as CSV.
limits:
  - "A flag is a reason to look again: at the paper, the seat plan, the proctor's notes, or a short oral question. Never grade on a flag alone. Strong students who skip homework get flagged too."
  - "The relative-grading limits (A about 30–35%, A + B about 70%) are typical Korean university rules. Your school's rule is the one that counts."
  - "It needs at least five scores on a test for the z-scores, and ten students for the bimodal check."
  - "The report has student numbers. Keep it on your own computer."
---
## Use it when

Grades are due. Before you send them, you want to know two things: does the class look like a normal class, and is there a score that does not fit the student who earned it? A student who missed a quarter of the classes and did half the homework, then scored 98% on the midterm, is worth a second look. So is a test where half the class got full marks.

## What it checks

**Per class**

| Check | Note when |
|---|---|
| Mean, median, standard deviation, skew, histogram | always shown |
| Letter grades | A over about 35%, or A + B over about 70% |
| Ceiling | 30% or more of the class at 95% or above on one test (too easy, or answers shared?) |
| Two groups | the totals split into two humps (Sarle's bimodality coefficient over 0.555 with little skew): often absences or missing submissions |
| Skew | totals piled at the top or at the bottom |

**Per student** (z-scores within the class)

| Flag | When |
|---|---|
| high test, low attendance | a test score of 80% or more and in the top part of the class, while missing 15% or more of the hours |
| test above coursework | a test z-score at least 2 above the same student's homework and attendance |
| jump between tests | two tests of the same student at least 2 z apart, in either direction |
| lone top score | one score 2.5 standard deviations above a class whose mean is under 60% |

A drop between tests is flagged too: a very high first test followed by an ordinary second one is the pattern of a student who was later caught with a phone.

## With the final sheet

On a `FINAL_attendance_<class>.xlsx` it reads the Total, Grade, absences, homework and attendance points, and every test score column, so nothing needs setting up. Your file is never opened for writing: Excel or LibreOffice calculates a copy in a temporary folder.
