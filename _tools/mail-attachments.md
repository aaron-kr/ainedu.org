---
title: "Large mail check"
title_ko: "대용량 메일 점검"
summary: "Save the biggest emails of a full Gmail account to your computer, then find out which attachments you already have elsewhere, so you know what is safe to delete."
summary_ko: "가득 찬 Gmail에서 용량이 큰 메일을 컴퓨터에 저장하고, 첨부 파일이 다른 곳에도 있는지 찾아 줍니다. 무엇을 지워도 되는지 알 수 있습니다."
order: 405
visible: false
level: 3
group: archive
when: [end, anytime]
uses: [gmail, files]
status: testing
file: mail_attachments.py
limits:
  - "It has been tested with made-up mail only, not yet on a real mailbox."
  - "It compares contents. A design you changed and saved again counts as a different file."
  - "Google Drive is checked only through Drive for desktop, on Windows, and only files Google keeps a checksum for."
  - "Google ends the sign-in of a test app after 7 days. Delete the token file in `ainedu-private` and sign in again."
  - "The saved mails hold names and private messages. Keep the folder on your computer."
needs: |
  Python 3.10 or newer, `pip install google-api-python-client google-auth-oauthlib`, and a disk with room for the mails.
howto:
  - |
    Download `mail_attachments.py` (button above) and [`gmail_fetch.py`](~/downloads/gmail_fetch.py) into the same folder. `gmail_fetch.py` does the Google sign-in.
  - |
    **Once:** in Google Cloud Console, turn on the **Gmail API**, make an OAuth client of type *Desktop app*, save it as `credentials.json` in `ainedu-private`, and add your address as a **test user**.
  - |
    **Save the large mails** (over 10 MB). A browser opens: choose the same address.

    ```
    python mail_attachments.py download --address your.name@gmail.com --to "D:/Gmail large mail"
    ```
  - |
    **Compare** the attachments with your disks and Google Drives:

    ```
    python mail_attachments.py compare --to "D:/Gmail large mail" --disks D: E: --cloud
    ```
  - |
    Open `report.csv`. It shows, for each conversation, which files you already have, where, and what is missing. Then delete the mails in Gmail yourself and empty the Trash.
howto_out: |
  In the folder you chose: every mail as an `.eml` file, its attachments, `report.csv`, and `tick-these.txt` for the [Inbox cleaner](~/tools/inbox-cleaner/).
ko:
  needs: |
    Python 3.10 이상, `pip install google-api-python-client google-auth-oauthlib`, 메일을 저장할 공간이 있는 디스크.
  howto_out: |
    지정한 폴더에 메일마다 `.eml` 파일, 첨부 파일, `report.csv`, 그리고 [메일함 정리](~/tools/inbox-cleaner/)에 쓰는 `tick-these.txt`가 생깁니다.
  howto:
    - |
      `mail_attachments.py`(위 버튼)와 [`gmail_fetch.py`](~/downloads/gmail_fetch.py)를 같은 폴더에 내려받으세요. 구글 로그인은 `gmail_fetch.py`가 맡습니다.
    - |
      **한 번만:** Google Cloud Console에서 **Gmail API**를 켜고, *데스크톱 앱* 유형의 OAuth 클라이언트를 만들어 `ainedu-private`에 `credentials.json`으로 저장한 뒤, 내 주소를 **테스트 사용자**로 추가하세요.
    - |
      **큰 메일을 저장하세요**(10MB 초과). 브라우저가 열리면 같은 주소를 고르세요.

      ```
      python mail_attachments.py download --address your.name@gmail.com --to "D:/Gmail large mail"
      ```
    - |
      첨부 파일을 디스크와 구글 드라이브의 파일과 **비교하세요.**

      ```
      python mail_attachments.py compare --to "D:/Gmail large mail" --disks D: E: --cloud
      ```
    - |
      `report.csv`를 여세요. 대화마다 이미 가지고 있는 파일, 그 위치, 없는 파일이 나옵니다. 그다음 Gmail에서 직접 메일을 지우고 휴지통을 비우세요.
  limits:
    - |
      가상 메일로만 시험했고 실제 메일함에서는 아직 실행하지 않았습니다.
    - |
      내용으로 비교합니다. 고쳐서 다시 저장한 디자인 파일은 다른 파일로 봅니다.
    - |
      구글 드라이브는 Windows의 데스크톱용 Drive를 통해서만, 구글이 체크섬을 보관하는 파일만 확인합니다.
    - |
      구글은 테스트 앱의 로그인을 7일 뒤에 끝냅니다. `ainedu-private`의 토큰 파일을 지우고 다시 로그인하세요.
    - |
      저장한 메일에는 이름과 사적인 내용이 있습니다. 폴더를 내 컴퓨터에만 두세요.
---
## Use it when

Gmail says your storage is full, and the biggest mails hold files you may or may not have saved somewhere else.

## Good to know

- It only reads your mail. It cannot delete or send anything.
- `--disks` takes drive letters or folders. `--cloud` checks your Google Drives without downloading them.
- Add `--weak L:` for a place you may lose, such as a school Drive. A copy there does not count as safe.
- If you stop the download, run the same line again. It continues where it stopped.
- The list of mails to delete leaves out any conversation from the last 12 months. Change that with `--recent-months`.

<!-- ko -->

## 이럴 때 쓰세요

Gmail 저장 공간이 가득 찼는데, 큰 메일의 첨부 파일을 다른 곳에 저장해 두었는지 확실하지 않을 때 씁니다.

## 알아 두세요

- 메일을 읽기만 합니다. 지우거나 보낼 수 없습니다.
- `--disks`에는 드라이브 문자나 폴더를 적습니다. `--cloud`는 구글 드라이브를 내려받지 않고 확인합니다.
- 학교 드라이브처럼 없어질 수 있는 곳은 `--weak L:`처럼 적으세요. 그곳의 사본은 안전한 사본으로 세지 않습니다.
- 내려받기를 멈췄다면 같은 명령을 다시 실행하세요. 멈춘 곳부터 이어집니다.
- 지워도 되는 메일 목록에는 최근 12개월 안의 대화가 들어가지 않습니다. `--recent-months`로 바꿀 수 있습니다.
