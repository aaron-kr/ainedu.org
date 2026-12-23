---
title: "Week-1 roster form"
title_ko: "1주차 명단 설문"
summary: "One Google Form per class in week 1–2: student number, GitHub username, Classroom e-mail and KakaoTalk name. The attendance sheet's Roster tab then shows who is missing and what to fix, so matching accounts is done in September, not December."
summary_ko: "1–2주차에 반마다 구글 설문 하나로 학번, 깃허브 아이디, 클래스룸 이메일, 카카오톡 이름을 받습니다. 출석부의 명단 탭이 누가 빠졌고 무엇을 고칠지 보여 주므로 계정 맞추기를 12월이 아니라 9월에 끝냅니다."
order: 0.5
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
---
## Use it when

Every homework checker matches work to students by an account: a GitHub username, a Classroom name, a KakaoTalk nickname. When those were never collected, December is detective work: "S****" in Classroom, "devking99" on GitHub and a nickname in the chat, all one student. One required form at the start of term removes most of it.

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
