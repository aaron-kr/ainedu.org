---
title: "Google Classroom collector"
title_ko: "구글 클래스룸 수집기"
summary: "List every assignment and submission in your Google Classroom courses, with a preview of each file."
summary_ko: "구글 클래스룸의 모든 과제와 제출물을 모으고 파일 미리보기를 저장합니다."
order: 4
group: classroom
when: [weekly]
status: setup
shot: google-classroom-collector
shot_alt: "Illustration of a table of made-up students with submission marks for three weeks"
shot_kind: illustration
file: google_classroom_collector.ipynb
limits:
  - "It saves previews, not the files themselves."
  - "Two students with the same display name overwrite each other."
  - "`o` means that a file was attached, nothing more."
config: |
  "google_classroom": {
    "classes": [
      {
        "id": "COURSE_ID_FROM_URL",
        "label": "DC",
        "expected_types": [],
        "weekly": false,
        "notes": "one DOCX per student"
      }
    ],
    "rerun": {}
  }
---
## Use it when
You collect weekly work in Google Classroom and are tired of opening files one at a time.

## What you get
- The first page of every attached file, saved as a picture and sorted by class and assignment
- One CSV per class showing who submitted, who did not, and who sent the wrong type of file

## One-time setup
The notebook explains how to create a free Google sign-in for yourself. While your Google app is in "Testing", Google ends the sign-in after 7 days, so you will need to sign in again from time to time.

## Keep the files safe
Pictures are saved with student names. Keep the output in your private folder and delete it when grading is over.

<div class="note"><p>Only the setup steps of this shared copy have been tested. The original was used in real classes.</p></div>
