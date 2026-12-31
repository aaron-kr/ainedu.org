---
title: "SQL project grader (AI)"
title_ko: "SQL 프로젝트 채점 (AI)"
summary: "Asked Claude to score database projects on eight points."
summary_ko: "데이터베이스 프로젝트를 8개 항목으로 채점하도록 Claude에게 요청했습니다."
order: 340
visible: false
level: 3
group: exams
when: [final]
uses: [sql, ai]
status: held
shot: db-final-grader
shot_alt: "Illustration of AI draft scores for three coded students, with a note about what went wrong"
shot_kind: illustration
ko:
  shot_alt: |-
    코드로 표시한 학생 3명의 AI 초안 점수와 무엇이 잘못되었는지 적은 메모를 보여 주는 설명용 그림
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

<!-- ko -->

## 하던 일
프로젝트마다 SQL과 보고서를 모아 Claude에게 8개 항목의 점수를 요청했습니다.

## 공유하지 않는 이유
- 학생 과제를 AI 서비스에 보냈습니다. 한국의 대학 가이드라인은 그렇게 하지 말라고 합니다 <span class="pg">(13쪽)</span>.
- 본문에 없어도 파일 이름에 학번이 들어 있을 수 있습니다.
- 한 과목의 채점 기준에 묶여 있습니다.

## 배운 점
긴 파일은 보내기 전에 뒷부분이 잘렸습니다. 첫 JOIN이 잘린 부분에 있을 때도 모델은 JOIN 점수를 주었습니다. **보지도 못한 코드를 채점한 것입니다.**

테이블과 조인 개수는 일반 코드로 세면 됩니다. AI는 판단이 필요한 질문에만 쓰고, 그 근거를 확인하세요.
