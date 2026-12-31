---
title: "Submission folder tree"
title_ko: "제출 폴더 구조 보기"
summary: "A quick first look at a batch of submissions, with the number of files in each folder."
summary_ko: "제출물 전체의 폴더 구조와 파일 수를 먼저 훑어봅니다."
order: 170
visible: false
level: 3
group: repos
when: [weekly]
uses: [github]
status: ready
shot: directory-tree
shot_alt: "Folder tree of made-up student repos with file counts"
file: directory_tree.ipynb
limits:
  - "Folder names contain student usernames. Do not paste the tree into a chat or an AI service."
config: |
  "directory_tree": {
    "root": "C:/path/to/submissions"
  }
needs: |
  Python 3. Nothing else to install.
howto_first:
  - |
    Download or unzip the batch of submissions into one folder.
howto:
  - |
    Open the saved text file (on screen, files appear above the folder they belong to).
howto_out: |
  `ainedu-private/out/`
ko:
  shot_alt: |-
    가상 학생 저장소의 폴더 구조와 파일 수
  needs: |
    Python 3. 더 설치할 것은 없습니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      제출물을 한 폴더에 내려받거나 압축을 푸세요.
  howto:
    - |
      저장된 텍스트 파일을 여세요(화면에서는 파일이 자기 폴더보다 위에 나옵니다).
  limits:
    - |
      폴더 이름에 학생 아이디가 있습니다. 결과를 채팅이나 AI 서비스에 붙여넣지 마세요.
---
## Use it when
You have just downloaded a batch and want to know what is in it before you choose another tool.

The tree is saved as a text file. Read that file: on screen, files appear above the folder they belong to.

<!-- ko -->

## 이럴 때 쓰세요
제출물을 막 내려받았고, 다른 도구를 고르기 전에 무엇이 들어 있는지 알고 싶을 때 씁니다.

폴더 구조는 텍스트 파일로 저장됩니다. 화면에서는 파일이 자기 폴더보다 위에 나오므로 저장된 파일을 읽으세요.
