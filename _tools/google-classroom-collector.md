---
title: "Google Classroom collector"
title_ko: "구글 클래스룸 수집기"
summary: "List every assignment and submission in one or several Google Classroom courses, with a preview of each file and, if you want, the file itself named by student."
summary_ko: "구글 클래스룸 수업 하나 또는 여러 개의 모든 과제와 제출물을 모으고, 파일 미리보기와 (원하면) 학번_이름으로 바꾼 원본 파일을 저장합니다."
order: 4
group: classroom
when: [weekly]
uses: [classroom]
status: setup
shot: google-classroom-collector
shot_alt: "Illustration of a table of made-up students with submission marks for three weeks"
shot_kind: illustration
file: google_classroom_collector.ipynb
limits:
  - "The 학번 in file names comes from the school email address. Students who joined with a personal Gmail get their display name only."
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
      },
      {
        "id": ["COURSE_ID_2", "COURSE_ID_3"],
        "label": ["AC", "Info"],
        "expected_types": [],
        "weekly": false,
        "notes": ["photos of handwritten homework", "ipynb files"],
        "output_path": ["D:/Teaching/Spring-2026/AC", "D:/Teaching/Spring-2026/Info"]
      }
    ],
    "save_files": false,
    "rerun": {}
  }
needs: |
  Python 3, `pip install google-api-python-client google-auth-oauthlib requests pillow pdf2image`, and a free Google Cloud sign-in (one-time, explained in the notebook).
howto_first:
  - |
    **One time only:** follow the notebook's first section to create a Google Cloud project with the Classroom and Drive APIs, and save its *Desktop app* sign-in file as `credentials.json` in your private folder (step 2 makes it).
howto:
  - |
    Copy each class's ID from its Classroom address (`classroom.google.com/c/<ID>`) into the settings. Set `"save_files": true` if you want the files themselves.
  - |
    The first run opens a Google sign-in in your browser: allow **every** permission it lists. A long run can be stopped and started again; files already saved are skipped.
  - |
    Open each class's CSV, and the pictures or files sorted by assignment.
howto_out: |
  `ainedu-private/out/classroom/`, or `<output_path>/_classroom` for a class that sets `output_path`.
run_stats:
  - { n: "4", label: "classes" }
  - { n: "155", label: "students" }
  - { n: "40", label: "assignments" }
  - { n: "168", label: "minutes, every file saved" }
run_note: "One real term with \"save_files\": true, December 2026: 168 minutes for the first full run. Later runs skip what is already saved."
---
## Use it when
You collect weekly work in Google Classroom and are tired of opening files one at a time.

## What you get
- The first page of every attached file, saved as a picture and sorted by class and assignment
- One CSV per class showing who submitted, who did not, and who sent the wrong type of file
- With `"save_files": true`, the submitted files themselves, renamed `학번_이름_<original name>` (Google Docs saved as PDF, Sheets as XLSX). Classroom knows who handed in each file even when the file is called `IMG_2041.jpg`, so nothing has to be read from the picture.
- In each assignment folder, `_instructions.md` (your instructions, due date and materials) and `_submissions.csv` (when each student turned it in, and whether Classroom calls it late). The [notebook homework check](../ipynb-homework-check/) reads the turn-in times.

## Several classes at once
List one entry per class, or, as in the second entry above, give one entry whose fields are lists in the same order as `id`. A field with one value (`expected_types: []`, `weekly: false`) applies to every class. `output_path` puts each class's results in `<output_path>/_classroom` instead of the private folder.

## Signing in again
While your Google app is in "Testing", Google ends the sign-in after 7 days, so you will need to sign in again from time to time. If it warns that a permission is missing, delete `token.json` from your private folder and sign in again, ticking every box.

## Keep the files safe
Pictures are saved with student names. Keep the output in your private folder and delete it when grading is over.

<div class="note"><p>Only the setup steps of this shared copy have been tested. The original was used in real classes.</p></div>
