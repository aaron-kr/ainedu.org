---
title: "QR attendance app"
title_ko: "QR 출석 앱"
summary: "Students scan a code on the classroom screen to check in, and the teacher exports a table."
summary_ko: "학생이 강의실 화면의 QR 코드를 찍어 출석하고, 교수자는 표로 내려받습니다."
order: 1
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
---
The check-in page only opens from a live code, so you will see a waiting page if you visit it now.

## Why a code, not a face

No camera, no face matching. The US Department of Education's 2024 toolkit names biometric identification "to take attendance" among the higher-risk uses of AI in schools (p. 7). A code on the screen does the job without collecting anything about the student's body.
