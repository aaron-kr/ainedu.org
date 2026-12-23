---
title: "SQL project grader (AI)"
title_ko: "SQL 프로젝트 채점 (AI)"
summary: "Asked Claude to score database projects on eight points."
summary_ko: "데이터베이스 프로젝트를 8개 항목으로 채점하도록 Claude에게 요청했습니다."
order: 16
group: exams
when: [final]
uses: [sql, ai]
status: held
shot: db-final-grader
shot_alt: "Illustration of AI draft scores for three coded students, with a note about what went wrong"
shot_kind: illustration
---
## What it did
It collected each project's SQL and report, and asked Claude for a score on eight points.

## Why it is not shared
- It sent student work to an AI service, and Korea's university guideline says not to <span class="pg">(p. 13)</span>.
- File names can carry student numbers, even when the text does not.
- It is tied to one course's rubric.

## What we learned
Long files were cut short before they were sent. Sometimes the first JOIN came after the cut, and the model gave marks for JOINs anyway. **It scored code it had never seen.**

Counting tables and joins is a job for ordinary code. Keep AI for questions that need judgement, and check its evidence.
