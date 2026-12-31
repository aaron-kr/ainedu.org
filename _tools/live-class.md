---
title: "Live class check"
title_ko: "수업 중 확인 (입장 퀴즈 · 과제 확인 · 출구 티켓)"
summary: "Three QR scans per class: an entrance quiz on the big screen, a homework check halfway, and an exit ticket. Attendance and marks come out of it."
summary_ko: "수업마다 QR 세 번: 큰 화면으로 하는 입장 퀴즈, 중간 과제 확인, 출구 티켓. 출석과 점수가 함께 정리됩니다."
order: 80
visible: false
level: 3
group: attendance
when: [every-class]
uses: [qr]
status: testing
link: "https://courses.aaron.kr/live/"
link_label: "Open the student page"
needs: |
  A projector and a phone for each student. Your own copy needs a free Firebase project.
howto:
  - |
    Before class, write a set: a few quiz questions, one question that only someone who did the homework can answer, and an exit question.
  - |
    **Entrance quiz.** Show the QR code. Students check in on their phones, then answer from the big screen: four colours, one tap, a timer.
  - |
    **Homework check,** any time in the middle. Did you hand it in, the evidence question, and a short preview of the next homework.
  - |
    **Exit ticket,** in the last minutes. One to three short written answers. A very thin answer gets one friendly "can you add a sentence?".
  - |
    Press **End class & save marks**, and export the table.
howto_out: |
  Attendance, late arrivals, and one o / ~ / \ mark per part for each student.
limits:
  - "A check-in shows that a phone was used, not who held it. The spot check picks a student at random to call out."
  - "The quiz shows what the class remembers today. Do not read much into one student's one answer."
  - "Tested with a simulated class only, not yet with real students."
ko:
  link_label: "학생 화면 열기"
  needs: |
    프로젝터와 학생마다 휴대폰 한 대. 직접 운영하려면 무료 Firebase 프로젝트가 필요합니다.
  howto:
    - |
      수업 전에 한 세트를 준비하세요: 퀴즈 몇 문제, 과제를 한 사람만 답할 수 있는 질문 하나, 출구 질문 하나.
    - |
      **입장 퀴즈.** QR 코드를 보여 주세요. 학생은 휴대폰으로 출석한 뒤 큰 화면을 보고 답합니다. 네 가지 색, 한 번 누르기, 제한 시간.
    - |
      **과제 확인,** 수업 중간 아무 때나. 제출했는지, 확인 질문, 다음 과제 미리보기.
    - |
      **출구 티켓,** 마지막 몇 분. 짧은 서술형 답 1~3개를 씁니다. 너무 짧은 답에는 "한 문장 더 써 줄래요?"라고 한 번만 묻습니다.
    - |
      **End class & save marks**를 누르고 표를 내보내세요.
  howto_out: |
    출석, 지각, 그리고 학생마다 단계별 o / ~ / \ 표시.
  limits:
    - |
      출석은 휴대폰이 쓰였다는 뜻이지 누가 들고 있었는지는 알 수 없습니다. 무작위 호명으로 직접 확인하세요.
    - |
      퀴즈는 오늘 학급이 무엇을 기억하는지 보여 줍니다. 한 학생의 답 하나에 큰 의미를 두지 마세요.
    - |
      가상 학급으로만 시험했고 실제 학생과는 아직 쓰지 않았습니다.
---
## Use it when

You want students to arrive on time, stay to the end and keep up every week, without collecting paper. The reasoning behind the three parts is on the [Methods](~/methods/#three-checks) page.

<!-- ko -->

## 이럴 때 쓰세요

종이를 걷지 않고도 학생이 제시간에 오고, 끝까지 남고, 매주 따라오게 하고 싶을 때 쓰세요. 세 단계로 나눈 이유는 [수업 방법](~/methods/#three-checks) 페이지에 있습니다.
