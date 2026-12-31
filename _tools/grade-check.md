---
title: "Grade check"
title_ko: "성적 분포 점검"
summary: "Looks at each class's grades before you submit them: the spread, a histogram, the letter grades against the usual relative-grading limits, tests where too many students hit the top, and the students whose test scores are far above their own attendance and homework."
summary_ko: "성적 제출 전에 반별 성적을 점검합니다: 분포와 히스토그램, 상대평가 비율, 만점자가 너무 많은 시험, 그리고 출석·과제에 비해 시험 점수만 크게 높은 학생을 보여 줍니다."
order: 370
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학급 32명의 보고서. 총점 히스토그램, 평균, 중앙값, 퍼짐, 등급과 함께 다시 볼 학생 2명이 있습니다. 한 명은 수업의 27%를 빠지고 중간고사 98%, 다른 한 명은 기말 점수가 자기 과제보다 훨씬 높습니다.
  run_note: |-
    2026년 12월, 실제 한 학기의 최종 성적 시트 9개. 44%가 A를 받은 수업과, 40% 이상이 95%를 넘은 시험을 찾아냈습니다.
  run_labels:
    - "수업"
    - "학생"
    - "다시 볼 학생"
  needs: |
    Python 3와 `pip install openpyxl`. 최종 성적 시트에는 사본에서 수식을 계산할 엑셀(Windows)이나 LibreOffice도 필요합니다.
  howto_out: |
    실행할 때마다 마크다운 보고서 하나(히스토그램, 등급, 메모, 학번으로 적은 다시 볼 학생 표)와 같은 표의 CSV.
  howto:
    - |
      `grade_check.py`를 내려받으세요(위 버튼).
    - |
      [최종 성적 시트](~/tools/final-sheet/)가 있는 폴더나 점수표 파일에 실행하세요.

      ```
      python grade_check.py "path/to/semester"
      python grade_check.py scores.csv --total Total --tests Mid,Fin --abs Abs --hours 45 --hw HW --att Att
      ```

      CSV의 점수는 100점 만점이고, `--hours`는 결석 비율 계산에 쓸 수업 시간 수입니다.
    - |
      화면의 요약(개수만)을 읽고 보고서를 여세요: `~/ainedu-private/out/grade_check/`의 `grade_check_<날짜>.md`와 `.csv`(또는 `--out 폴더`).
  limits:
    - |
      표시는 다시 보라는 뜻입니다. 답안지, 좌석표, 감독 메모를 보거나 짧게 구두로 물어보세요. 표시만으로 점수를 정하지 마세요. 과제를 안 하는 우수한 학생도 표시됩니다.
    - |
      상대평가 한도(A 약 30–35%, A + B 약 70%)는 한국 대학의 흔한 규정입니다. 소속 학교의 규정이 우선입니다.
    - |
      z점수에는 시험마다 점수가 5개 이상, 두 봉우리 검사에는 학생이 10명 이상 필요합니다.
    - |
      보고서에 학번이 있습니다. 내 컴퓨터에만 두세요.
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

<!-- ko -->

## 이럴 때 쓰세요

성적을 낼 때가 되었습니다. 제출하기 전에 두 가지를 알고 싶습니다. 반의 분포가 정상적인가, 그리고 학생과 어울리지 않는 점수가 있는가. 수업의 4분의 1을 빠지고 과제를 절반만 한 학생이 중간고사에서 98%를 받았다면 다시 볼 만합니다. 반의 절반이 만점을 받은 시험도 그렇습니다.

## 확인하는 것

**반 전체**

| 항목 | 메모를 남기는 때 |
|---|---|
| 평균, 중앙값, 표준편차, 치우침, 히스토그램 | 항상 표시 |
| 등급 | A가 약 35%를 넘거나 A + B가 약 70%를 넘을 때 |
| 천장 | 한 시험에서 30% 이상이 95%를 넘을 때(너무 쉬웠나, 답을 공유했나?) |
| 두 집단 | 총점이 두 봉우리로 나뉠 때(치우침이 작고 Sarle 이봉성 계수가 0.555 초과): 결석이나 미제출이 흔한 원인 |
| 치우침 | 총점이 위나 아래로 몰릴 때 |

**학생별**(반 안에서의 z점수)

| 표시 | 조건 |
|---|---|
| high test, low attendance | 수업 시간의 15% 이상을 빠졌는데 시험은 80% 이상이고 반 상위권 |
| test above coursework | 시험 z점수가 같은 학생의 과제·출석보다 2 이상 높음 |
| jump between tests | 같은 학생의 두 시험이 어느 방향으로든 z점수 2 이상 차이 |
| lone top score | 평균이 60% 미만인 시험에서 혼자 표준편차 2.5 이상 높음 |

시험 점수가 떨어진 경우도 표시합니다. 첫 시험은 아주 높고 두 번째는 평범한 것이, 나중에 휴대전화를 쓰다 적발된 학생에게서 나타난 모습입니다.

## 최종 성적 시트와 함께

`FINAL_attendance_<수업>.xlsx`에서는 총점, 등급, 결석, 과제·출석 점수, 모든 시험 점수 열을 읽으므로 설정할 것이 없습니다. 원본 파일은 쓰기용으로 열지 않습니다. 엑셀이나 LibreOffice가 임시 폴더의 사본을 계산합니다.
