---
title: "Similarity grader for PHP"
title_ko: "PHP 유사도 채점"
summary: "Sort PHP submissions by how close they are to a reference solution."
summary_ko: "기준 답안과 얼마나 비슷한지에 따라 PHP 제출물을 정렬합니다."
order: 12
group: homework
when: [midterm, final]
uses: [php]
status: ready
shot: php-grader
shot_alt: "Scores out of thirty for six made-up students, with average, lowest and highest"
file: php_grader.ipynb
limits:
  - "A different but correct solution scores lower than a copy of the reference."
  - "In `final` mode, any written answer gets full marks until you read it."
config: |
  "php_grader": {
    "teacher_github": "your-username",
    "roster_tsv": "php_roster.tsv",
    "mode": "final",
    "midterm_folder": "C:/path/to/7-php-midterm-submissions",
    "final_folder": "C:/path/to/15-php-final-submissions"
  }
needs: |
  Python 3. Nothing else to install.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
  - |
    Make `php_roster.tsv` (username and name) in your private folder, and change the file names and features in the code to your task.
howto:
  - |
    Read the lowest scores first: a low score means *read this one*.
howto_out: |
  `ainedu-private/out/`
---
## Use it when
A large class wrote the same few files and you want to know which ones to read first.

It mixes two measures: how similar the text is, and whether the expected features are there.

## Read it like this
In the made-up class, `demo-elm` wrote one file in a different way. Its similarity was only 0.45 and it lost two points, yet it uses a perfectly normal loop. **A low score means "read this one", not "this is bad".**

## Make it fit your task
The file names and features are set in the code for one course. Change them for yours.
