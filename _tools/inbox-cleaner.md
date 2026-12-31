---
title: "Inbox cleaner"
title_ko: "메일함 정리"
summary: "A Google Sheet that sorts, archives and unsubscribes for one Gmail account, and brings back the student mail you have not answered."
summary_ko: "Gmail 계정 하나를 맡아 메일을 분류하고, 보관하고, 구독을 해지하는 구글 시트입니다. 답장하지 않은 학생 메일은 다시 꺼내 줍니다."
order: 40
visible: false
level: 2
group: routine
when: [start, weekly]
uses: [gmail, excel]
status: testing
needs: |
  A Gmail account and Google Sheets.
howto:
  - |
    Make a new Google Sheet, open **Extensions → Apps Script** and paste in the script and its settings file.
  - |
    Reload the sheet and run **Set up tabs** from the new *Inbox cleaner* menu. Fill in your labels and the *Keep forever* list.
  - |
    Run **Scan senders**, then choose for each sender: unsubscribe, archive, label or keep.
  - |
    Run **Preview** first. It shows how many threads each step would touch and changes nothing. Then **Run now**.
  - |
    When you are happy, turn on the weekly run. The *live sweep* starts as a dry run too: read two or three digests before you let it act.
howto_out: |
  The Log tab and a digest e-mail say what was moved.
limits:
  - "It has been checked offline but not yet run on a real mailbox. Start with an account that does not matter much."
  - "Old newsletters go to the Trash, which Gmail empties after 30 days."
  - "It works on one account at a time: each account needs its own copy of the sheet."
ko:
  needs: |
    Gmail 계정과 구글 시트.
  howto:
    - |
      새 구글 시트를 만들고 **확장 프로그램 → Apps Script**에 스크립트와 설정 파일을 붙여넣으세요.
    - |
      시트를 새로 고친 뒤 *Inbox cleaner* 메뉴에서 **Set up tabs**를 실행하세요. 라벨과 *Keep forever* 목록을 채우세요.
    - |
      **Scan senders**를 실행하고 보낸 사람마다 구독 해지, 보관, 라벨, 유지 중 하나를 고르세요.
    - |
      먼저 **Preview**를 실행하세요. 단계마다 몇 개가 바뀌는지만 보여 주고 아무것도 바꾸지 않습니다. 그다음 **Run now**를 누르세요.
    - |
      마음에 들면 매주 실행을 켜세요. *live sweep*도 처음에는 시험 실행입니다. 요약 메일을 두세 번 읽어 본 뒤 실제로 움직이게 하세요.
  howto_out: |
    무엇을 옮겼는지는 Log 탭과 요약 메일에 나옵니다.
  limits:
    - |
      오프라인 점검만 마쳤고 실제 메일함에서는 아직 실행하지 않았습니다. 덜 중요한 계정에서 시작하세요.
    - |
      오래된 뉴스레터는 휴지통으로 갑니다. Gmail은 휴지통을 30일 뒤에 비웁니다.
    - |
      한 번에 한 계정만 다룹니다. 계정마다 시트 사본이 필요합니다.
---
## Use it when

Student mail gets lost between newsletters, and you find an unanswered question three weeks later. The sheet clears out the noise, and a thread from a person that you have not answered within 7 days comes back to the top, starred.

<!-- ko -->

## 이럴 때 쓰세요

뉴스레터 사이에 학생 메일이 묻혀서 3주 뒤에야 답하지 않은 질문을 발견한 적이 있다면 쓰세요. 불필요한 메일은 치우고, 7일 동안 답장하지 않은 메일은 별표를 달아 받은편지함 위로 다시 올립니다.
