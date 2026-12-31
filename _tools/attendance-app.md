---
title: "QR attendance app"
title_ko: "QR 출석 앱"
summary: "Students scan a code on the classroom screen to check in, and the teacher exports a table."
summary_ko: "학생이 강의실 화면의 QR 코드를 찍어 출석하고, 교수자는 표로 내려받습니다."
order: 70
visible: false
level: 3
group: attendance
when: [every-class]
uses: [qr]
status: live
shot: attendance-app
shot_alt: "Attendance page showing that no session is open"
shot_kind: live
link: "https://courses.aaron.kr/attend/"
link_label: "Open the check-in page"
limits:
  - "Students who never check in do not appear in the exported table. Compare it with your class list."
  - "Week numbers in the export count weeks that had a session, so a holiday week shifts the later numbers."
needs: |
  A screen the class can see, and students with phones. Nothing to install.
howto:
  - |
    Open a session on the teacher page and show its code on the projector.
  - |
    Students scan the code with a phone and enter their student number and name.
  - |
    After class, export one table per class, with a column for each session.
  - |
    To turn the export into present, late and absent, run it through the [QR attendance table](~/tools/qr-attendance-processor/).
ko:
  shot_alt: |-
    열린 세션이 없다고 표시된 출석 페이지
  link_label: |-
    출석 페이지 열기
  needs: |
    학생 모두가 볼 수 있는 화면과 학생의 휴대전화. 설치할 것은 없습니다.
  howto:
    - |
      교사 페이지에서 세션을 열고 빔프로젝터 화면에 코드를 띄우세요.
    - |
      학생이 휴대전화로 코드를 찍고 학번과 이름을 입력합니다.
    - |
      수업이 끝나면 수업별로 표를 내보내세요. 세션마다 열이 하나씩 있습니다.
    - |
      내보낸 표를 출석, 지각, 결석으로 바꾸려면 [QR 출석표 만들기](~/tools/qr-attendance-processor/)로 처리하세요.
  limits:
    - |
      한 번도 출석하지 않은 학생은 내보낸 표에 나오지 않습니다. 수강생 명단과 비교하세요.
    - |
      표의 주차는 세션이 있었던 주만 셉니다. 휴일로 쉰 주가 있으면 그 뒤의 번호가 밀립니다.
---
The check-in page only opens from a live code, so you will see a waiting page if you visit it now.

## Why a code, not a face

No camera, no face matching. The US Department of Education's 2024 toolkit names biometric identification "to take attendance" among the higher-risk uses of AI in schools (p. 7). A code on the screen does the job without collecting anything about the student's body.

<!-- ko -->

출석 페이지는 실시간 코드로만 열립니다. 지금 방문하면 대기 화면이 보입니다.

## 얼굴이 아니라 코드를 쓰는 이유

카메라도, 얼굴 인식도 쓰지 않습니다. 미국 교육부의 2024년 안내서는 "출석 확인"을 위한 생체 인식을 학교에서 위험도가 높은 AI 활용으로 꼽습니다(7쪽). 화면의 코드는 학생의 신체 정보를 전혀 모으지 않고 같은 일을 합니다.
