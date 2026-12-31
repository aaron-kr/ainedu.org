---
title: "De-identification lab"
title_ko: "비식별화 실습"
summary: "A hands-on lesson in Korean: remove personal details from medical notes, then see what still leaks."
summary_ko: "의료 메모에서 개인정보를 지우고, 무엇이 여전히 새어 나오는지 직접 확인하는 실습입니다."
order: 410
visible: false
level: 2
group: privacy
when: [anytime]
uses: [ai]
status: ready
shot: deidentification-lab
shot_alt: "Made-up medical notes with details replaced by labels, and a table showing that names still leak in 8 of 12 cases"
file: deidentification_lab_student.ipynb
stats: false
limits:
  - "Passing this lab's checks does not make real data safe to share."
needs: |
  Python 3 and `pip install pandas matplotlib numpy cryptography`, or Google Colab. No API key.
howto:
  - |
    Download the notebook (button above).
  - |
    Open it in VS Code, Jupyter or Google Colab (*File → Upload notebook*).
  - |
    Run it from the top, one section at a time. It takes about 90 minutes in class.
ko:
  shot_alt: |-
    개인정보를 이름표로 바꾼 가상 의료 메모와, 12건 중 8건에서 이름이 여전히 드러남을 보여 주는 표
  needs: |
    Python 3와 `pip install pandas matplotlib numpy cryptography`, 또는 Google Colab. API 키는 필요 없습니다.
  howto:
    - |
      노트북을 내려받으세요(위 버튼).
    - |
      VS Code, Jupyter 또는 Google Colab(*파일 → 노트 업로드*)에서 여세요.
    - |
      처음부터 한 부분씩 실행하세요. 수업에서 약 90분 걸립니다.
  limits:
    - |
      이 실습의 점검을 통과했다고 실제 데이터를 공유해도 안전한 것은 아닙니다.
---
## Who it is for
University students and teachers. It takes about 90 minutes, needs no API key, and is written in Korean. Every patient in it is made up by the program.

## What students do
1. Find the personal details in made-up medical notes.
2. Remove them with simple rules, then with a function written by an AI, and compare the two.
3. Give the same patient the same false name each time.
4. Try to identify someone after the names are gone.
5. Test how adding noise protects privacy and costs accuracy.

## The lesson
Simple rules removed every ID number and every date, but **a name was still there in 8 of 12 notes**. Deleting names is harder than it looks, and that matters before any student work goes near an AI service.

<!-- ko -->

## 대상
대학생과 교사를 위한 실습입니다. 약 90분 걸리고 API 키가 필요 없으며 한국어로 되어 있습니다. 나오는 환자는 모두 프로그램이 만든 가상 인물입니다.

## 학생이 하는 일
1. 가상 의료 메모에서 개인정보를 찾습니다.
2. 간단한 규칙으로 지우고, AI가 쓴 함수로도 지운 뒤 둘을 비교합니다.
3. 같은 환자에게는 매번 같은 가명을 붙입니다.
4. 이름을 지운 뒤에도 누구인지 알아낼 수 있는지 시도합니다.
5. 잡음을 더하면 개인정보가 얼마나 보호되고 정확도는 얼마나 떨어지는지 시험합니다.

## 배우는 점
간단한 규칙으로 주민번호 같은 식별 번호와 날짜는 모두 지웠지만, **메모 12건 중 8건에는 이름이 남아 있었습니다.** 이름 지우기는 보기보다 어렵습니다. 학생 과제를 AI 서비스에 넣기 전에 꼭 알아야 할 점입니다.
