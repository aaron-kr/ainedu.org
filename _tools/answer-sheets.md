---
title: "Standard answer sheets"
title_ko: "표준 답안지"
summary: "Three A4 answer sheets that SnapScore reads: 75 multiple choice; 40 MC + 12 fill-in-the-blank with a teacher o/~/x strip; 50 MC + a free-response box with a teacher points strip. All with a bubbled 10-digit student number."
summary_ko: "SnapScore가 읽는 A4 답안지 세 종류: 객관식 75문항, 객관식 40 + 빈칸 12 (교사용 o/~/x 칸), 객관식 50 + 서술형 (교사용 점수 칸). 모두 10자리 학번 마킹란이 있습니다."
order: 13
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
