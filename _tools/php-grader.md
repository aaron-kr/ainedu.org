---
title: "Similarity grader for PHP"
title_ko: "PHP 유사도 채점"
summary: "Sort PHP submissions by how close they are to a reference solution."
summary_ko: "기준 답안과 얼마나 비슷한지에 따라 PHP 제출물을 정렬합니다."
order: 260
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생 6명의 30점 만점 점수와 평균, 최저, 최고 점수
  needs: |
    Python 3. 더 설치할 것은 없습니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
    - |
      비공개 폴더에 `php_roster.tsv`(아이디와 이름)를 만들고, 코드의 파일 이름과 기능 목록을 과제에 맞게 바꾸세요.
  howto:
    - |
      가장 낮은 점수부터 읽으세요. 낮은 점수는 *이것을 읽어 보라*는 뜻입니다.
  limits:
    - |
      방법이 다른 올바른 답이 기준 답안을 베낀 것보다 낮은 점수를 받습니다.
    - |
      `final` 모드에서는 서술형 답이 있기만 하면 교사가 읽기 전까지 만점입니다.
---
## Use it when
A large class wrote the same few files and you want to know which ones to read first.

It mixes two measures: how similar the text is, and whether the expected features are there.

## Read it like this
In the made-up class, `demo-elm` wrote one file in a different way. Its similarity was only 0.45 and it lost two points, yet it uses a perfectly normal loop. **A low score means "read this one", not "this is bad".**

## Make it fit your task
The file names and features are set in the code for one course. Change them for yours.

<!-- ko -->

## 이럴 때 쓰세요
학생이 많은 수업에서 모두 같은 파일 몇 개를 작성했고, 무엇부터 읽어야 할지 알고 싶을 때 씁니다.

두 가지를 섞어 봅니다. 글자가 얼마나 비슷한지와, 있어야 할 기능이 있는지입니다.

## 이렇게 읽으세요
가상 학급에서 `demo-elm`은 파일 하나를 다른 방식으로 썼습니다. 유사도가 0.45뿐이라 2점을 잃었지만, 코드의 반복문은 아무 문제가 없습니다. **낮은 점수는 "읽어 보라"는 뜻이지 "잘못했다"는 뜻이 아닙니다.**

## 과제에 맞게 바꾸기
파일 이름과 기능 목록은 한 과목에 맞춰 코드에 들어 있습니다. 내 과제에 맞게 바꾸세요.
