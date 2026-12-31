---
title: "Excuse finder"
title_ko: "결석 사유 찾기"
summary: "Collect a term's absence and excuse messages from KakaoTalk exports and Gmail into one sheet: who, which class day, why, whether evidence came, and your reply."
summary_ko: "한 학기 동안 카카오톡과 Gmail로 받은 결석·공결 메시지를 한 시트에 모읍니다. 누가, 어느 수업일에, 왜, 증빙이 왔는지, 내가 뭐라고 답했는지."
order: 310
visible: false
level: 3
group: attendance
when: [final, end]
uses: [kakao, gmail]
status: ready
shot: excuse-finder
shot_alt: "A requests sheet built from three made-up KakaoTalk chats: a fever with a clinic note, a visa appointment on two days, reserve forces training, and a student who says the app marked them absent by mistake."
file: excuse_finder.py
limits:
  - "It finds messages by keywords in Korean and English. A message that is only a photo has no words to find, so look through the all_messages sheet once."
  - "Dates written as weekdays or 'tomorrow' are worked out from the day the message was sent, and marked so you can check them."
  - "KakaoTalk names are nicknames. It does not match them to your roster; fill in the student number yourself."
  - "The workbook holds names and messages. Keep it on your computer."
  - "It suggests. Whether an absence is excused is your decision, under your school's rules."
needs: |
  Python 3 and `pip install openpyxl` (for Gmail also `google-api-python-client google-auth-oauthlib`).
howto:
  - |
    **Export the KakaoTalk chats.** In the PC app, open a chat → menu → *Export chat* (대화 내용 내보내기). Save every `.txt` in one folder.
  - |
    **Download the term's email** (optional) with [`gmail_fetch.py`](~/downloads/gmail_fetch.py). The first time it asks for read-only access; see the note below for the one-time Google setup.
  - |
    Download `excuse_finder.py` (button above) and run it on both:

    ```
    python gmail_fetch.py --account teaching --since 2026-09-01
    python excuse_finder.py --since 2026-09-01 --kakao "KakaoTalk chats" --gmail ainedu-private/out/messages/gmail-teaching.jsonl
    ```
  - |
    Open the workbook, read the **requests** sheet, and fill in **Student no.** and **Decision** for each row.
  - |
    Copy the excused days into your attendance file as `e`, then run the [attendance check](~/tools/attendance-compare/).
howto_out: |
  A workbook in `ainedu-private/out/excuses/` with a **requests** sheet and an **all_messages** sheet.
run_stats:
  - { n: "18", label: "KakaoTalk chats" }
  - { n: "151", label: "messages" }
  - { n: "12 of 12", label: "requests found" }
run_note: "One real term, December 2026, checked against a full reading: one false alarm, no request missed."
ko:
  shot_alt: |-
    가상 카카오톡 대화 3개로 만든 requests 시트. 병원 확인서가 있는 발열, 이틀에 걸친 비자 업무, 예비군 훈련, 앱이 결석으로 잘못 표시했다는 학생이 있습니다.
  run_note: |-
    2026년 12월, 실제 한 학기를 사람이 모두 읽은 결과와 비교: 잘못 찾은 것 1건, 놓친 요청 0건.
  run_labels:
    - "카카오톡 대화방"
    - "메시지"
    - "찾은 요청"
  needs: |
    Python 3와 `pip install openpyxl`(Gmail을 쓰면 `google-api-python-client google-auth-oauthlib`도).
  howto_out: |
    `ainedu-private/out/excuses/`의 엑셀 파일. **requests** 시트와 **all_messages** 시트가 있습니다.
  howto:
    - |
      **카카오톡 대화를 내보내세요.** PC 앱에서 대화방 → 메뉴 → *대화 내용 내보내기*. 모든 `.txt`를 한 폴더에 저장하세요.
    - |
      **학기 이메일을 내려받으세요**(선택). [`gmail_fetch.py`](~/downloads/gmail_fetch.py)를 씁니다. 처음에는 읽기 전용 권한을 요청합니다. 한 번만 하는 구글 설정은 아래를 보세요.
    - |
      `excuse_finder.py`를 내려받아(위 버튼) 둘 다에 실행하세요.

      ```
      python gmail_fetch.py --account teaching --since 2026-09-01
      python excuse_finder.py --since 2026-09-01 --kakao "KakaoTalk chats" --gmail ainedu-private/out/messages/gmail-teaching.jsonl
      ```
    - |
      엑셀 파일을 열어 **requests** 시트를 읽고, 줄마다 **Student no.**와 **Decision**을 채우세요.
    - |
      공결로 인정한 날을 출석부에 `e`로 옮긴 뒤 [출석 대조](~/tools/attendance-compare/)를 실행하세요.
  limits:
    - |
      한국어와 영어 핵심어로 메시지를 찾습니다. 사진만 보낸 메시지에는 찾을 단어가 없으니 all_messages 시트를 한 번 훑어보세요.
    - |
      요일이나 "내일"처럼 쓴 날짜는 메시지를 보낸 날을 기준으로 계산하고, 확인할 수 있게 표시합니다.
    - |
      카카오톡 이름은 별명입니다. 명단과 자동으로 맞추지 않으니 학번은 직접 적으세요.
    - |
      파일에 이름과 메시지가 있습니다. 내 컴퓨터에만 두세요.
    - |
      제안만 합니다. 공결 인정 여부는 학교 규정에 따라 교사가 결정합니다.
---
## Use it when

It is the end of term, attendance has to be final, and the excuses are scattered across a term of KakaoTalk chats and email: "I'm sick today", a photo of a clinic note two days later, a certificate sent a month after the event. Going back through all of it by hand takes hours.

## Email

`gmail_fetch.py` skips newsletters, no-reply senders and the Promotions, Social and Forums tabs, and keeps whole threads with your replies. It needs a Google Cloud project with the Gmail API switched on and a *Desktop app* OAuth client saved as `credentials.json` in your private folder, the same set-up as the [Google Classroom collector](../google-classroom-collector/). Use one `--account` name per Gmail address.

## What you get

A workbook with two sheets:

| Sheet | What it shows |
|---|---|
| **requests** | One row per request: the chat or sender, when they wrote, the class day(s) they mean and how that was worked out, the reason, whether evidence was sent (photos, files, 진단서, tickets), their words, your reply, and empty **Class**, **Student no.**, **Decision** and **Note** columns. Decision has a drop-down: excused, not excused, late only, ask for evidence, not an absence. |
| **all_messages** | Everything in the term, one row per message, with filters. |

A request is the student's message *plus the next three days of the chat*, both sides, because the dates and the photo often arrive after your first reply.

| Reason | Found by |
|---|---|
| hospital / sick | 병원, 아파, 진단서, sick, fever, doctor … |
| military | 예비군, 민방위 |
| official / school event (공결) | 공결, 대회, 학회, conference, competition, a ministry programme … |
| family / funeral, job / interview, visa / immigration, transport | their usual words in both languages |
| left early, late | 조퇴, 지각, left early, had to leave … |
| attendance record question | "the app shows me absent", LMS, missing hours … |

## How well it works

On one real term of 18 KakaoTalk chats (151 messages), checked against a full reading: it found all 12 requests, raised one false alarm (an *award* certificate), and missed one student who sent only a photo.

<!-- ko -->

## 이럴 때 쓰세요

학기 말이라 출석을 확정해야 하는데, 결석 사유가 한 학기 동안의 카카오톡과 이메일에 흩어져 있습니다. "오늘 아파요", 이틀 뒤에 온 진단서 사진, 행사 한 달 뒤에 온 확인서까지. 손으로 모두 다시 찾으려면 몇 시간이 걸립니다.

## 이메일

`gmail_fetch.py`는 뉴스레터, 발신 전용 주소, 프로모션·소셜·포럼 탭을 건너뛰고, 내 답장을 포함한 대화 전체를 남깁니다. Gmail API를 켠 Google Cloud 프로젝트와, 비공개 폴더에 `credentials.json`으로 저장한 *데스크톱 앱* OAuth 클라이언트가 필요합니다. [구글 클래스룸 수집기](../google-classroom-collector/)와 같은 설정입니다. Gmail 주소마다 `--account` 이름을 하나씩 쓰세요.

## 결과물

시트 두 개가 있는 엑셀 파일입니다.

| 시트 | 내용 |
|---|---|
| **requests** | 요청마다 한 줄: 대화방이나 보낸 사람, 쓴 때, 해당 수업일과 계산 방법, 사유, 증빙을 보냈는지(사진, 파일, 진단서, 승차권), 학생의 말, 내 답장, 빈 **Class**, **Student no.**, **Decision**, **Note** 열. Decision은 목록에서 고릅니다: 공결, 불인정, 지각만 인정, 증빙 요청, 결석 아님. |
| **all_messages** | 학기의 모든 메시지, 한 줄에 하나씩, 필터 포함. |

요청 하나는 학생의 메시지와 *그 뒤 3일 동안의 대화*(양쪽 모두)입니다. 날짜나 사진은 첫 답장 뒤에 오는 일이 많기 때문입니다.

| 사유 | 찾는 단어 |
|---|---|
| 병원·질병 | 병원, 아파, 진단서, sick, fever, doctor … |
| 군 | 예비군, 민방위 |
| 공식 행사 (공결) | 공결, 대회, 학회, conference, competition, 정부 부처 프로그램 … |
| 가족·장례, 취업·면접, 비자·출입국, 교통 | 두 언어에서 흔히 쓰는 말 |
| 조퇴, 지각 | 조퇴, 지각, left early, had to leave … |
| 출석 기록 문의 | "앱에 결석으로 나와요", LMS, 빠진 시간 … |

## 얼마나 정확한가

실제 한 학기의 카카오톡 대화방 18개(메시지 151개)를 사람이 모두 읽은 결과와 비교했습니다. 요청 12건을 모두 찾았고, 1건은 잘못 찾았으며(*상장*), 사진만 보낸 학생 1명은 놓쳤습니다.
