---
title: "Written-answer grader (AI)"
title_ko: "서술형 답안 채점 (AI)"
summary: "Asked Claude for a first-pass score on six written exam questions."
summary_ko: "서술형 시험 6문항의 1차 점수를 Claude에게 요청했습니다."
order: 270
visible: false
level: 3
group: exams
when: [midterm]
uses: [paper, ai]
status: held
shot: db-midterm-grader
shot_alt: "Illustration of AI draft scores for three coded students, each marked not checked by the teacher"
shot_kind: illustration
ko:
  shot_alt: |-
    코드로 표시한 학생 3명의 AI 초안 점수를 보여 주는 설명용 그림. 모두 교사 확인 전이라고 표시되어 있습니다.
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

<!-- ko -->

## 하던 일
워드 파일을 하나씩 읽어 채점 기준과 함께 Claude에게 보내고, 문항마다 점수와 짧은 의견을 저장했습니다.

## 공유하지 않는 이유
- 지시문에 정답이 들어 있습니다.
- 한국의 대학 가이드라인은 학생 제출물을 AI 도구에 입력하지 말라고 합니다 <span class="pg">(13쪽)</span>. 비슷한 일을 하기 전에 학교에 먼저 물어보세요.
- 같은 답안에 대한 교사의 점수와 비교해 본 사람이 아직 없습니다.

## 배운 점
- 그림은 전혀 보지 못했습니다. 모델은 그림이 있다는 사실만 알았습니다.
- 처리에 실패한 답안을 경고 없이 건너뛰었습니다. 도구는 하지 못한 일을 항상 알려야 합니다.

[학교가 허용할 때 채점에 AI를 쓰는 방법]({{ '/best-practices/teachers/' | relative_url }}#grading)을 읽어 보세요.
