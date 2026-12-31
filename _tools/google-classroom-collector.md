---
title: "Google Classroom collector"
title_ko: "구글 클래스룸 수집기"
summary: "List every assignment and submission in one or several Google Classroom courses, with a preview of each file and, if you want, the file itself named by student."
summary_ko: "구글 클래스룸 수업 하나 또는 여러 개의 모든 과제와 제출물을 모으고, 파일 미리보기와 (원하면) 학번_이름으로 바꾼 원본 파일을 저장합니다."
order: 100
visible: false
level: 3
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
ko:
  shot_alt: |-
    가상 학생들의 3주간 제출 표시를 보여 주는 설명용 표 그림
  run_note: |-
    2026년 12월, `"save_files": true`로 실행한 실제 한 학기: 첫 전체 실행에 168분. 다음부터는 이미 저장한 파일을 건너뜁니다.
  run_labels:
    - "수업"
    - "학생"
    - "과제"
    - "분, 모든 파일 저장"
  needs: |
    Python 3, `pip install google-api-python-client google-auth-oauthlib requests pillow pdf2image`, 그리고 무료 Google Cloud 로그인 설정(한 번만, 노트북에 설명).
  howto_out: |
    `ainedu-private/out/classroom/`, 또는 `output_path`를 정한 수업은 `<output_path>/_classroom`.
  howto_first:
    - |
      **처음 한 번만:** 노트북의 첫 부분을 따라 Classroom과 Drive API를 켠 Google Cloud 프로젝트를 만들고, *데스크톱 앱* 로그인 파일을 비공개 폴더(2단계에서 만듦)에 `credentials.json`으로 저장하세요.
  howto:
    - |
      수업마다 클래스룸 주소(`classroom.google.com/c/<ID>`)의 ID를 설정에 복사하세요. 파일 자체도 받으려면 `"save_files": true`로 바꾸세요.
    - |
      처음 실행하면 브라우저에 구글 로그인이 열립니다. 나오는 권한을 **모두** 허용하세요. 오래 걸리면 멈췄다가 다시 시작해도 되며, 이미 저장한 파일은 건너뜁니다.
    - |
      수업별 CSV와, 과제별로 정리된 그림이나 파일을 여세요.
  limits:
    - |
      파일 이름의 학번은 학교 이메일 주소에서 가져옵니다. 개인 Gmail로 들어온 학생은 표시 이름만 나옵니다.
    - |
      표시 이름이 같은 두 학생은 서로의 파일을 덮어씁니다.
    - |
      `o`는 파일이 첨부되었다는 뜻일 뿐입니다.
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

<!-- ko -->

## 이럴 때 쓰세요
구글 클래스룸으로 매주 과제를 받고, 파일을 하나씩 여는 데 지쳤을 때 씁니다.

## 결과물
- 첨부 파일마다 첫 쪽을 그림으로 저장해 수업과 과제별로 정리
- 수업마다 누가 냈고, 안 냈고, 다른 종류의 파일을 냈는지 보여 주는 CSV
- `"save_files": true`면 제출 파일 자체를 `학번_이름_<원래 이름>`으로 저장(구글 문서는 PDF, 시트는 XLSX). 파일 이름이 `IMG_2041.jpg`여도 클래스룸이 누가 냈는지 알고 있으므로 그림에서 읽어 낼 것이 없습니다.
- 과제 폴더마다 `_instructions.md`(내 안내문, 마감일, 자료)와 `_submissions.csv`(학생별 제출 시각, 클래스룸의 지각 여부). [노트북 과제 확인](../ipynb-homework-check/)이 이 제출 시각을 읽습니다.

## 여러 수업을 한 번에
수업마다 항목을 하나씩 만들거나, 위의 두 번째 항목처럼 한 항목의 값을 `id`와 같은 순서의 목록으로 쓰세요. 값이 하나인 필드(`expected_types: []`, `weekly: false`)는 모든 수업에 적용됩니다. `output_path`를 쓰면 결과가 비공개 폴더 대신 `<output_path>/_classroom`에 저장됩니다.

## 다시 로그인하기
구글 앱이 "테스트" 상태면 로그인이 7일 뒤에 끝나므로 가끔 다시 로그인해야 합니다. 권한이 없다는 경고가 나오면 비공개 폴더의 `token.json`을 지우고, 모든 칸을 선택해 다시 로그인하세요.

## 파일을 안전하게
그림은 학생 이름으로 저장됩니다. 결과는 비공개 폴더에 두고 채점이 끝나면 지우세요.

<div class="note"><p>이 공유본은 설정 단계만 시험했습니다. 원본은 실제 수업에서 썼습니다.</p></div>
