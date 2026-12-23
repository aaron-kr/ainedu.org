---
title: "README link counter"
title_ko: "README 링크 세기"
summary: "Count the links in each README, for homework that is handed in as a link."
summary_ko: "링크로 제출하는 과제에서 README에 적힌 링크 수를 셉니다."
order: 9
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
---
## Use it when
Students submit a web page, video or shared document by pasting its address into `README.md`.

It shows who submitted nothing, and who has no README at all. In the made-up class, `demo-oak` wrote the links in `notes.txt` by mistake, so the tool reports NO README.
