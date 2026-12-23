---
title: "Written-answer grader (AI)"
title_ko: "서술형 답안 채점 (AI)"
summary: "Asked Claude for a first-pass score on six written exam questions."
summary_ko: "서술형 시험 6문항의 1차 점수를 Claude에게 요청했습니다."
order: 15
group: exams
when: [midterm]
uses: [paper, ai]
status: held
shot: db-midterm-grader
shot_alt: "Illustration of AI draft scores for three coded students, each marked not checked by the teacher"
shot_kind: illustration
---
## What it did
It read each Word file, sent the text with a rubric to Claude, and saved a score and a short comment for every question.

## Why it is not shared
- Its instructions contain an answer key.
- Korea's university guideline tells teachers not to enter student submissions into AI tools <span class="pg">(p. 13)</span>. Ask your university before doing anything like this.
- Nobody has yet compared its scores with a teacher's scores on the same papers.

## What we learned
- It never saw the diagrams. The model only knew that a picture was there.
- A paper that failed to process was skipped without a warning. A tool should always say what it did not do.

Read [how to use AI in grading, if your school allows it]({{ '/best-practices/teachers/' | relative_url }}#grading).
