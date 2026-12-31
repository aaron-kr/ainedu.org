---
title: "SnapTest"
title_ko: "SnapTest 종이 없는 시험"
summary: "Short chapter tests on phones or lab computers: one question at a time, a timer on each, different questions and numbers for every student, and a lock when someone leaves the page."
summary_ko: "휴대폰이나 실습실 컴퓨터로 보는 단원 시험입니다. 문제는 한 번에 하나씩, 문제마다 제한 시간이 있고, 학생마다 문제와 숫자가 다릅니다. 화면을 벗어나면 시험이 잠깁니다."
order: 50
visible: false
level: 3
group: exams
when: [start, weekly, midterm, final]
uses: [qr, excel]
status: testing
needs: |
  A question bank (a Google Sheet or CSV), a class list, and a phone or computer for each student.
howto:
  - |
    Write the question bank in a Google Sheet and load it on the teacher page. Every load shows a preview and a check for broken questions.
  - |
    Paste the class list, choose the rules (lock or submit automatically, time per question) and press **Create test**.
  - |
    Show the QR code. Students type their student number and wait.
  - |
    Press **Start** and watch the live grid. A locked student turns red; you decide whether to unlock.
  - |
    Press **End test**, save the results file into your class folder, then delete the test from the server.
howto_out: |
  One results file per test, with a statistics page: timelines, time away from the page, answers per question.
limits:
  - "It cannot see a second phone, a photo of the screen or a friend. That is still the job of the person in the room."
  - "A locked screen is a reason to look, not proof: calls and low-battery messages lock it too."
  - "Tried in demo mode only so far, not yet with a real class."
ko:
  needs: |
    문제 은행(구글 시트 또는 CSV), 학생 명단, 학생마다 휴대폰이나 컴퓨터 한 대.
  howto:
    - |
      구글 시트에 문제 은행을 만들고 교사 화면에서 불러오세요. 불러올 때마다 미리보기와 오류 점검이 나옵니다.
    - |
      학생 명단을 붙여넣고 규칙(잠금 또는 자동 제출, 문제당 시간)을 고른 뒤 **Create test**를 누르세요.
    - |
      QR 코드를 보여 주세요. 학생은 학번을 입력하고 기다립니다.
    - |
      **Start**를 누르고 실시간 현황을 보세요. 잠긴 학생은 빨간색으로 바뀌고, 풀어 줄지는 교사가 정합니다.
    - |
      **End test**를 누르고 결과 파일을 수업 폴더에 저장한 뒤 서버에서 시험을 지우세요.
  howto_out: |
    시험마다 결과 파일 하나와 통계 화면이 나옵니다. 시간 흐름, 화면을 벗어난 시간, 문제별 응답을 볼 수 있습니다.
  limits:
    - |
      두 번째 휴대폰, 화면을 찍은 사진, 옆 친구는 알 수 없습니다. 그것은 여전히 시험장에 있는 사람의 몫입니다.
    - |
      화면이 잠긴 것은 확인할 이유일 뿐 증거가 아닙니다. 전화나 배터리 부족 알림으로도 잠깁니다.
    - |
      지금까지는 데모 모드로만 시험했고, 실제 수업에서는 아직 쓰지 않았습니다.
---
## Use it when

You want a short test every week or two without printing, collecting and marking paper, and you want each student's answers to be their own. It also works as a first-day check of what students already know.

For longer exams on paper, see [SnapScore](~/tools/snapscore-demo/).

<!-- ko -->

## 이럴 때 쓰세요

인쇄하고, 걷고, 채점하는 일 없이 한두 주마다 짧은 시험을 보고 싶을 때, 그리고 학생이 각자 자기 답을 쓰게 하고 싶을 때 쓰세요. 첫날 학생이 이미 아는 것을 확인하는 데도 좋습니다.

종이로 보는 긴 시험은 [SnapScore](~/tools/snapscore-demo/)를 보세요.
