---
title: "De-identification lab"
title_ko: "비식별화 실습"
summary: "A hands-on lesson in Korean: remove personal details from medical notes, then see what still leaks."
summary_ko: "의료 메모에서 개인정보를 지우고, 무엇이 여전히 새어 나오는지 직접 확인하는 실습입니다."
order: 20
group: privacy
when: [anytime]
status: ready
shot: deidentification-lab
shot_alt: "Made-up medical notes with details replaced by labels, and a table showing that names still leak in 8 of 12 cases"
file: deidentification_lab_student.ipynb
limits:
  - "Passing this lab's checks does not make real data safe to share."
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

## How to run it
Open it in VS Code, Jupyter or Google Colab and run it from the top. It needs `pandas` and `matplotlib`.
