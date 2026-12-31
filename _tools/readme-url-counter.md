---
title: "README link counter"
title_ko: "README 링크 세기"
summary: "Count the links in each README, for homework that is handed in as a link."
summary_ko: "링크로 제출하는 과제에서 README에 적힌 링크 수를 셉니다."
order: 160
visible: false
level: 3
group: repos
when: [weekly]
uses: [github]
status: ready
shot: readme-url-counter
shot_alt: "List of made-up students with the number of links in each README"
file: readme_url_counter.ipynb
limits:
  - "Links that were already in the starter README are counted."
  - "It does not check that a link opens, or who can see it."
config: |
  "readme_url_counter": {
    "teacher_github": "your-username",
    "root": "C:/path/to/submissions",
    "slug": "assignment-slug"
  }
needs: |
  Python 3. Nothing else to install.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
howto:
  - |
    Open the CSV: the links found in each README, and NO README where there is none.
howto_out: |
  `ainedu-private/out/`
ko:
  shot_alt: |-
    가상 학생들의 README마다 링크 수를 적은 목록
  needs: |
    Python 3. 더 설치할 것은 없습니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
  howto:
    - |
      CSV를 여세요. README마다 찾은 링크가 있고, README가 없으면 NO README라고 나옵니다.
  limits:
    - |
      시작 README에 원래 있던 링크도 셉니다.
    - |
      링크가 열리는지, 누가 볼 수 있는지는 확인하지 않습니다.
---
## Use it when
Students submit a web page, video or shared document by pasting its address into `README.md`.

It shows who submitted nothing, and who has no README at all. In the made-up class, `demo-oak` wrote the links in `notes.txt` by mistake, so the tool reports NO README.

<!-- ko -->

## 이럴 때 쓰세요
학생이 웹 페이지, 동영상, 공유 문서의 주소를 `README.md`에 붙여넣어 제출할 때 씁니다.

아무것도 내지 않은 학생과 README가 아예 없는 학생을 보여 줍니다. 가상 학급에서 `demo-oak`은 실수로 링크를 `notes.txt`에 써서 NO README로 나옵니다.
