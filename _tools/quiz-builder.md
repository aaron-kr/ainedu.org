---
title: "Quiz builder"
title_ko: "퀴즈 만들기"
summary: "One script that turns question sheets (multiple choice, fill in the blank, matching) into a shuffled, self-grading Google Form."
summary_ko: "문제 시트(객관식, 빈칸, 짝짓기)를 순서가 섞이고 자동 채점되는 구글 설문으로 바꿔 주는 스크립트입니다."
order: 220
visible: false
level: 2
group: exams
when: [weekly, midterm, final]
uses: [forms, excel]
status: testing
needs: |
  A Google account and your questions in a Google Sheet.
howto:
  - |
    Once: make a project at [script.google.com](https://script.google.com) and paste in the script and its settings file.
  - |
    Put the questions in Google Sheets, one tab per type, in the columns shown below.
  - |
    At the top of the script set the test name, the sheet links and the class folder. Run `checkSheets`, then `buildQuiz`.
  - |
    In the new form open **Settings → Responses** and choose when grades are released. A script cannot change this for you.
  - |
    On test day turn on **Accepting responses**.
howto_out: |
  A Google Form in your class folder, and its student link in the log.
limits:
  - "It has been checked offline but has not built a real form yet. Try a small sheet first."
  - "Google Forms marks fill-in answers by exact match. List every spelling you will accept."
  - "One response per student makes everyone sign in to Google. Students without an account cannot answer."
ko:
  needs: |
    구글 계정과 구글 시트에 정리한 문제.
  howto:
    - |
      처음 한 번: [script.google.com](https://script.google.com)에서 프로젝트를 만들고 스크립트와 설정 파일을 붙여넣으세요.
    - |
      구글 시트에 문제를 넣으세요. 유형마다 탭 하나, 열 순서는 아래 표와 같습니다.
    - |
      스크립트 맨 위에 시험 이름, 시트 링크, 수업 폴더를 적고 `checkSheets`, 이어서 `buildQuiz`를 실행하세요.
    - |
      새 설문의 **설정 → 응답**에서 점수 공개 시점을 고르세요. 이 설정은 스크립트로 바꿀 수 없습니다.
    - |
      시험 날 **응답 받기**를 켜세요.
  howto_out: |
    수업 폴더에 구글 설문이 생기고, 학생용 링크는 로그에 나옵니다.
  limits:
    - |
      오프라인 점검만 마쳤고 실제 설문은 아직 만들어 보지 않았습니다. 작은 시트로 먼저 시험하세요.
    - |
      구글 설문은 빈칸 답을 글자 그대로 비교합니다. 인정할 표기를 모두 적으세요.
    - |
      한 번만 응답하게 하면 모두 구글에 로그인해야 합니다. 계정이 없는 학생은 답할 수 없습니다.
---
## Question sheets

| Type | Columns |
|---|---|
| Multiple choice | question, answers 1–4, correct answer |
| Fill in the blank | question, accepted answers separated by a vertical bar |
| Matching | set, item, correct match, extra wrong options |

<!-- ko -->

## 문제 시트

| 유형 | 열 |
|---|---|
| 객관식 | 문제, 보기 1–4, 정답 |
| 빈칸 | 문제, 세로줄로 구분한 인정 답안 |
| 짝짓기 | 세트, 항목, 맞는 짝, 추가 오답 |
