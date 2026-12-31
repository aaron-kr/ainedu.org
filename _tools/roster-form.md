---
title: "Week-1 roster form"
title_ko: "1주차 명단 설문"
summary: "One Google Form per class in week 1–2: student number, GitHub username, Classroom e-mail and KakaoTalk name. The attendance sheet's Roster tab then shows who is missing and what to fix, so matching accounts is done in September, not December."
summary_ko: "1–2주차에 반마다 구글 설문 하나로 학번, 깃허브 아이디, 클래스룸 이메일, 카카오톡 이름을 받습니다. 출석부의 명단 탭이 누가 빠졌고 무엇을 고칠지 보여 주므로 계정 맞추기를 12월이 아니라 9월에 끝냅니다."
order: 30
visible: false
level: 2
kind: template
shot: roster-form
shot_kind: illustration
shot_alt: "A made-up week-1 roster form (student number, roster name, GitHub username, KakaoTalk name, absence rule) next to the Roster tab it fills: four rows green, one with a GitHub URL instead of a username and one with no answer in red."
group: attendance
when: [start]
uses: [forms, github, classroom, kakao, excel]
status: ready
file: roster_form.gs
run_note: "Built after a term in which matching names to GitHub, Classroom and KakaoTalk accounts took more grading time than reading the work."
needs: |
  A Google account (Apps Script, Forms and Sheets) and the [attendance sheet](~/tools/attendance-sheet/) for the Roster tab.
howto:
  - |
    Open [script.google.com](https://script.google.com) → **New project**, paste `roster_form.gs` (button above), and list your classes at the top (name, term, how many digits a student number has, your absence rule).
  - |
    Run **makeRosterForms** and allow access. The log shows each form's link and its response sheet.
  - |
    Post the link in week 1 **and again in week 2**: many students only arrive in week 2.
  - |
    In your attendance sheet, put `=IMPORTRANGE("response sheet URL","Form Responses 1!A1:I300")` in **Form!A1** (or paste the responses there).
  - |
    Open the **Roster** tab: missing forms, URLs typed instead of usernames, two students with one GitHub account and double submissions are listed in yellow. Fix them in week 2.
howto_out: |
  A Google Form and its response sheet per class. In the attendance sheet, the **Roster** tab (one row per student: form ✓ / missing, preferred name, GitHub, Classroom e-mail, KakaoTalk, came in week 1, problems) fills the **GitHub** column of the Attendance tab, which the [final sheet](~/tools/final-sheet/) and the homework checkers read.
limits:
  - "Students can still type a classmate's username or a new account later in the term. The Roster tab catches duplicates; a student who changes account mid-term must tell you (the form's help text asks them to)."
  - "The answer columns are read by position. Do not reorder the questions; adding new ones at the end is fine."
  - "The response sheet holds names, numbers and e-mails. Keep it in your own Drive."
ko:
  shot_alt: |-
    가상 1주차 명단 설문(학번, 명단 이름, 깃허브 아이디, 카카오톡 이름, 결석 규칙)과 그 응답으로 채운 Roster 탭. 네 줄은 초록, 아이디 대신 깃허브 URL을 쓴 줄이 하나, 응답이 없는 빨간 줄이 하나 있습니다.
  run_note: |-
    이름을 깃허브, 클래스룸, 카카오톡 계정과 맞추는 데 과제를 읽는 것보다 시간이 더 걸린 학기를 겪고 만들었습니다.
  needs: |
    구글 계정(Apps Script, 설문지, 시트)과, Roster 탭에 쓸 [출석부](~/tools/attendance-sheet/).
  howto_out: |
    수업마다 구글 설문과 응답 시트. 출석부의 **Roster** 탭(학생마다 한 줄: 설문 ✓ / 미제출, 부를 이름, 깃허브, 클래스룸 이메일, 카카오톡, 1주차 출석, 문제)이 Attendance 탭의 **GitHub** 열을 채우고, [최종 성적 시트](~/tools/final-sheet/)와 과제 점검 도구들이 그 열을 읽습니다.
  howto:
    - |
      [script.google.com](https://script.google.com) → **새 프로젝트**를 열고 `roster_form.gs`(위 버튼)를 붙여넣은 뒤, 맨 위에 수업을 적으세요(이름, 학기, 학번 자릿수, 결석 규칙).
    - |
      **makeRosterForms**를 실행하고 권한을 허용하세요. 로그에 설문마다 링크와 응답 시트가 나옵니다.
    - |
      1주차에 링크를 올리고 **2주차에 다시** 올리세요. 2주차에야 오는 학생이 많습니다.
    - |
      출석부의 **Form!A1**에 `=IMPORTRANGE("응답 시트 URL","Form Responses 1!A1:I300")`를 넣으세요(또는 응답을 붙여넣으세요). 응답 탭 이름이 한국어면 그 이름으로 바꾸세요.
    - |
      **Roster** 탭을 여세요. 미제출, 아이디 대신 쓴 URL, 같은 깃허브 계정을 쓴 두 학생, 중복 제출이 노란색으로 나옵니다. 2주차에 고치세요.
  limits:
    - |
      학생이 다른 사람의 아이디를 쓰거나 학기 중에 새 계정을 만들 수 있습니다. 중복은 Roster 탭이 잡지만, 학기 중에 계정을 바꾸면 학생이 알려야 합니다(설문 안내문에 그렇게 적혀 있습니다).
    - |
      응답 열은 순서로 읽습니다. 질문 순서를 바꾸지 마세요. 끝에 새 질문을 더하는 것은 괜찮습니다.
    - |
      응답 시트에 이름, 학번, 이메일이 있습니다. 내 드라이브에만 두세요.
---
## Use it when

Every homework checker matches work to students by an account: a GitHub username, a Classroom name, a KakaoTalk nickname. When those were never collected, December is detective work: "S\*\*\*\*" in Classroom, "devking99" on GitHub and a nickname in the chat, all one student. One required form at the start of term removes most of it.

## What the form asks

| Question | Check |
|---|---|
| Student number | digits only, the length you set |
| Name as on the school roster | required |
| Name you want me to use | optional |
| GitHub username | username only: no `@`, no `github.com/` |
| Classroom e-mail, if different | e-mail format; empty = the account they signed in with (collected automatically) |
| KakaoTalk name in the class chat | required |
| Absence rule | a checkbox: "I read it: 1/4 of class hours = F" |

## Week-1 bonus

Half of a class often misses week 1. The Roster tab marks who came (`.` or `x` in any week-1 hour). Type the bonus in **Setup → Week-1 bonus points** and the Total adds it for those students; leave it at 0 for no bonus.

<!-- ko -->

## 이럴 때 쓰세요

과제 점검 도구는 모두 계정으로 학생을 찾습니다. 깃허브 아이디, 클래스룸 이름, 카카오톡 별명입니다. 이것을 미리 모으지 않으면 12월은 탐정 놀이가 됩니다. 클래스룸의 "S\*\*\*\*", 깃허브의 "devking99", 대화방의 별명이 모두 한 학생입니다. 학기 초의 필수 설문 하나로 이 일이 대부분 사라집니다.

## 설문 내용

| 질문 | 확인 |
|---|---|
| 학번 | 숫자만, 정한 자릿수 |
| 학교 명단의 이름 | 필수 |
| 불러 주기를 바라는 이름 | 선택 |
| 깃허브 아이디 | 아이디만: `@`와 `github.com/` 없이 |
| 클래스룸 이메일(다르면) | 이메일 형식. 비우면 로그인한 계정(자동 수집) |
| 수업 대화방의 카카오톡 이름 | 필수 |
| 결석 규칙 | 확인란: "읽었습니다: 수업 시간의 1/4 결석 = F" |

## 1주차 보너스

반의 절반이 1주차에 빠지는 일이 흔합니다. Roster 탭은 1주차에 온 학생(1주차에 `.`나 `x`가 하나라도 있음)을 표시합니다. **Setup → Week-1 bonus points**에 점수를 넣으면 그 학생들의 합계에 더해집니다. 보너스가 없으면 0으로 두세요.
