---
title: "Python run checker"
title_ko: "파이썬 실행 확인"
summary: "Run every student's program with a 10-second limit and record whether it works."
summary_ko: "모든 학생의 프로그램을 10초 제한으로 실행하고 결과를 기록합니다."
order: 190
visible: false
level: 3
group: homework
when: [weekly, midterm]
uses: [python]
status: ready
shot: python-run-checker
shot_alt: "Eight made-up programs: four run, two stop with an error, one is missing, one times out"
file: python_run_checker.ipynb
limits:
  - "RUNS does not mean the answer is right."
config: |
  "python_run_checker": {
    "root": "C:/path/to/submissions"
  }
needs: |
  Python 3, and **a virtual machine, container or separate account**: it runs other people's code.
howto_first:
  - |
    Download the class's repos into one folder, for example with GitHub Classroom's **Download** button or `gh classroom clone student-repos`.
  - |
    Change the folder and file names in the code to your assignment's (see *Make it fit your task*).
howto:
  - |
    Open the results table: RUNS, ERROR, TIMEOUT or MISSING for each student.
howto_out: |
  `ainedu-private/out/`
ko:
  shot_alt: |-
    가상 프로그램 8개: 4개는 실행됨, 2개는 오류로 멈춤, 1개는 없음, 1개는 시간 초과
  needs: |
    Python 3, 그리고 **가상 머신이나 컨테이너, 별도 계정**. 다른 사람의 코드를 실행합니다.
  howto_out: |
    `ainedu-private/out/`
  howto_first:
    - |
      수업의 저장소를 한 폴더에 내려받으세요. GitHub Classroom의 **Download** 버튼이나 `gh classroom clone student-repos`를 쓰면 됩니다.
    - |
      코드의 폴더와 파일 이름을 내 과제에 맞게 바꾸세요(*과제에 맞게 바꾸기* 참고).
  howto:
    - |
      결과 표를 여세요. 학생마다 RUNS, ERROR, TIMEOUT, MISSING 중 하나입니다.
  limits:
    - |
      RUNS는 답이 맞다는 뜻이 아닙니다.
---
<div class="note"><p><strong>This runs code that other people wrote, on your computer.</strong> Use a virtual machine, a container, or a separate account with no access to your files. The tool hides environment variables that look like passwords or keys, but that is not enough on its own.</p></div>

## What you get

| Result | Meaning |
|---|---|
| RUNS | It finished without crashing |
| ERROR | It crashed. The last line of the error is saved |
| TIMEOUT | It was still going after 10 seconds, often an endless loop |
| MISSING | `main.py` or the sensor file was not found |

## Make it fit your task
It was written for a midterm with a `midterm` folder holding `main.py` and a `*sensor*.py` file. Change those names in the code for your own assignment.

<!-- ko -->

<div class="note"><p><strong>다른 사람이 쓴 코드를 내 컴퓨터에서 실행합니다.</strong> 가상 머신이나 컨테이너, 또는 내 파일에 접근할 수 없는 별도 계정을 쓰세요. 비밀번호나 키처럼 보이는 환경 변수는 숨기지만, 그것만으로는 충분하지 않습니다.</p></div>

## 결과물

| 결과 | 뜻 |
|---|---|
| RUNS | 오류 없이 끝남 |
| ERROR | 오류로 멈춤. 오류의 마지막 줄을 저장 |
| TIMEOUT | 10초 뒤에도 실행 중. 무한 반복인 경우가 많음 |
| MISSING | `main.py`나 센서 파일을 찾지 못함 |

## 과제에 맞게 바꾸기
`midterm` 폴더에 `main.py`와 `*sensor*.py` 파일이 있는 중간고사용으로 만들었습니다. 코드에서 이 이름들을 내 과제에 맞게 바꾸세요.
