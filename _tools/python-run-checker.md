---
title: "Python run checker"
title_ko: "파이썬 실행 확인"
summary: "Run every student's program with a 10-second limit and record whether it works."
summary_ko: "모든 학생의 프로그램을 10초 제한으로 실행하고 결과를 기록합니다."
order: 11
group: homework
when: [weekly, midterm]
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
