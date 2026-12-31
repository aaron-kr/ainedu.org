---
title: "Standard answer sheets"
title_ko: "표준 답안지"
summary: "Three A4 answer sheets that SnapScore reads: 75 multiple choice; 40 MC + 12 fill-in-the-blank with a teacher o/~/x strip; 50 MC + a free-response box with a teacher points strip. All with a bubbled 10-digit student number."
summary_ko: "SnapScore가 읽는 A4 답안지 세 종류: 객관식 75문항, 객관식 40 + 빈칸 12 (교사용 o/~/x 칸), 객관식 50 + 서술형 (교사용 점수 칸). 모두 10자리 학번 마킹란이 있습니다."
order: 230
visible: false
level: 1
kind: template
group: exams
when: [midterm, final]
uses: [paper]
status: ready
shot: answer-sheets
shot_kind: file
shot_alt: "The three blank answer sheets side by side: the same header with name, course, VERSION A-D and a 10 by 10 student-number grid; below it 75 bubble rows, or 40 rows and 12 answer lines with three small teacher circles each, or 50 rows and a large free-response box with a row of teacher point circles."
needs: |
  A printer (A4) and a dark pen or pencil for the students. To read them: [SnapScore](~/tools/snapscore-demo/).
howto:
  - |
    **Pick the sheet** for the test: only multiple choice, terms or vocabulary (blanks), or a short written answer (free response).
  - |
    **Print** the PDF below, one per student, plus a few spares. Tell students to write their student number in the boxes **and** fill one circle per digit, and to fill the VERSION letter of their paper.
  - |
    **Mark the teacher strips** (blanks and free response) with a dark pen before scanning: o / ~ / x for each blank, and one of 0-5 (plus +5 / +10) for the free response.
  - |
    **Scan the stack** and read it with SnapScore: answers, student numbers and your strip marks come out as one table to check.
limits:
  - "The student number is read from the circles, not from the handwriting. A missing or double circle reads `?` and goes to the check list; the boxes are there so you can type it."
  - "The fill-in-the-blank answers themselves are not read: you judge each one and mark the strip."
  - "Keep the four corner squares visible when scanning or photographing; a sheet without them is refused rather than guessed."
ko:
  shot_alt: |-
    빈 답안지 세 종류를 나란히 놓은 그림. 이름, 과목, VERSION A-D, 10×10 학번 마킹란이 있는 머리 부분은 같고, 아래는 각각 객관식 75문항, 객관식 40문항과 교사용 동그라미가 있는 답란 12줄, 객관식 50문항과 서술형 칸입니다.
  needs: |
    프린터(A4)와 학생이 쓸 진한 펜이나 연필. 읽을 때는 [SnapScore](~/tools/snapscore-demo/).
  howto:
    - |
      **답안지 고르기.** 객관식만 있는 시험, 용어·어휘(빈칸) 시험, 짧은 서술형 시험 중에서 맞는 것을 고르세요.
    - |
      아래 PDF를 학생 수만큼, 여분 몇 장과 함께 **인쇄**하세요. 학생에게 학번을 칸에 쓰고 **숫자마다 동그라미도 하나씩 칠하게** 하고, 시험지의 VERSION 글자도 칠하게 하세요.
    - |
      스캔하기 전에 진한 펜으로 **교사용 칸을 표시**하세요. 빈칸마다 o / ~ / x, 서술형은 0-5 중 하나(필요하면 +5 / +10)입니다.
    - |
      **답안지 묶음을 스캔**해 SnapScore로 읽으세요. 답, 학번, 교사용 표시가 확인용 표 하나로 나옵니다.
  limits:
    - |
      학번은 손글씨가 아니라 칠한 동그라미에서 읽습니다. 동그라미가 없거나 두 개면 `?`로 읽어 확인 목록에 올립니다. 그때 칸에 쓴 숫자를 보고 입력하세요.
    - |
      빈칸 채우기의 답 자체는 읽지 않습니다. 교사가 하나씩 판단해 표시 칸에 기록합니다.
    - |
      스캔하거나 촬영할 때 네 모서리의 사각형이 모두 보여야 합니다. 보이지 않는 답안지는 추측하지 않고 거부합니다.
---
## Use it when

A handwritten student number is the slowest part of grading a paper test: an 8-digit number written as 7, a digit that could be 1 or 7, a blank. On these sheets the student fills the number in circles (10 columns, enough for every school's numbers; shorter numbers leave columns empty), so a scan gives the number exactly.

## The three sheets

| File | Below the header | Use it for |
|---|---|---|
| [a4-75q-id10-v1.pdf]({{ '/downloads/a4-75q-id10-v1.pdf' | relative_url }}) | 75 multiple choice, 3 columns of 25 | a standard multiple-choice test |
| [a4-40q12b-id10-v1.pdf]({{ '/downloads/a4-40q12b-id10-v1.pdf' | relative_url }}) | 40 multiple choice + 12 answer lines (41-52), each with a teacher **o / ~ / x** strip | terms, vocabulary, short answers |
| [a4-50qfr-id10-v1.pdf]({{ '/downloads/a4-50qfr-id10-v1.pdf' | relative_url }}) | 50 multiple choice + one free-response box, teacher points **0-5, +5, +10** | a short explanation or essay |

Every sheet has the same header: name, course, date, **VERSION A-D** and the **student-number grid**. Answer circles are 5.8 mm; the ID circles are small (3.3 mm) to keep the header compact.

## How the teacher strips are scored

| Strip | Marks | Points |
|---|---|---|
| Blank line | o / ~ / x | o = full points for that blank, ~ = half, x or empty = 0 |
| Free response | one of 0-5, plus +5 and/or +10 | the digit plus the bonuses (0-20) |

You decide the points per blank and the maximum for the free response when you grade; the strips only record your judgement so nothing has to be typed.

## Ideas

- **Print the version letter on each paper** (A / B / C / D) and ask students to fill the same letter on the sheet. Then the sheets can be shuffled.
- **One sheet for every version**: the VERSION bubbles mean you print one stack of answer sheets for the whole class.
- **Spares**: students who fill two circles in a column often ask for a new sheet; let them, it saves a check later.

<!-- ko -->

## 이럴 때 쓰세요

종이 시험 채점에서 가장 오래 걸리는 것은 손으로 쓴 학번입니다. 8자리인데 7자리만 쓰거나, 1인지 7인지 알 수 없거나, 비어 있습니다. 이 답안지에서는 학생이 학번을 동그라미로 칠하므로 스캔하면 번호가 정확히 나옵니다. 10칸이라 어느 학교 학번이든 들어가고, 짧은 학번은 남는 칸을 비워 둡니다.

## 답안지 세 종류

| 파일 | 머리 아래 내용 | 용도 |
|---|---|---|
| [a4-75q-id10-v1.pdf]({{ '/downloads/a4-75q-id10-v1.pdf' | relative_url }}) | 객관식 75문항, 25문항씩 3단 | 일반 객관식 시험 |
| [a4-40q12b-id10-v1.pdf]({{ '/downloads/a4-40q12b-id10-v1.pdf' | relative_url }}) | 객관식 40문항 + 답란 12줄(41-52), 줄마다 교사용 **o / ~ / x** 칸 | 용어, 어휘, 단답형 |
| [a4-50qfr-id10-v1.pdf]({{ '/downloads/a4-50qfr-id10-v1.pdf' | relative_url }}) | 객관식 50문항 + 서술형 칸 하나, 교사용 점수 **0-5, +5, +10** | 짧은 설명이나 글쓰기 |

머리 부분은 모두 같습니다. 이름, 과목, 날짜, **VERSION A-D**, **학번 마킹란**이 있습니다. 답 동그라미는 5.8 mm이고, 학번 동그라미는 머리 부분을 줄이려고 작게(3.3 mm) 만들었습니다.

## 교사용 칸의 점수 계산

| 칸 | 표시 | 점수 |
|---|---|---|
| 빈칸 줄 | o / ~ / x | o = 그 빈칸의 만점, ~ = 절반, x 또는 빈칸 = 0 |
| 서술형 | 0-5 중 하나, 여기에 +5나 +10 | 숫자와 추가 점수의 합 (0-20) |

빈칸 하나의 배점과 서술형 만점은 채점할 때 정합니다. 교사용 칸은 판단을 기록할 뿐이며, 덕분에 점수를 따로 입력할 필요가 없습니다.

## 활용 방법

- **시험지마다 버전 글자(A / B / C / D)를 인쇄**하고, 학생에게 답안지에 같은 글자를 칠하게 하세요. 답안지가 섞여도 괜찮습니다.
- **모든 버전에 답안지 하나.** VERSION 칸이 있으니 반 전체가 같은 답안지를 씁니다.
- **여분 준비.** 한 열에 두 개를 칠한 학생은 새 답안지를 달라고 하곤 합니다. 바꿔 주면 나중에 확인할 일이 줄어듭니다.
