---
title: "Submission folder tree"
title_ko: "제출 폴더 구조 보기"
summary: "A quick first look at a batch of submissions, with the number of files in each folder."
summary_ko: "제출물 전체의 폴더 구조와 파일 수를 먼저 훑어봅니다."
order: 10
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
---
## Use it when
You have just downloaded a batch and want to know what is in it before you choose another tool.

The tree is saved as a text file. Read that file: on screen, files appear above the folder they belong to.
