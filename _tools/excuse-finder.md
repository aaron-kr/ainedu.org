---
title: "Excuse finder"
title_ko: "결석 사유 찾기"
summary: "Collect a term's absence and excuse messages from KakaoTalk exports and Gmail into one sheet: who, which class day, why, whether evidence came, and your reply."
summary_ko: "한 학기 동안 카카오톡과 Gmail로 받은 결석·공결 메시지를 한 시트에 모읍니다. 누가, 어느 수업일에, 왜, 증빙이 왔는지, 내가 뭐라고 답했는지."
order: 2.5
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
