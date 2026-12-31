---
title: "Team project check"
title_ko: "팀 프로젝트 점검"
summary: "Goes through every team repo for the parts of a data-science project (README, proposal, EDA, model, feature and final-tuning notebooks, report, slides), adds the presentation ratings, and writes one score per team, with a peer factor per student for the team-member feedback."
summary_ko: "팀 저장소마다 데이터 과학 프로젝트의 각 단계(README, 제안서, EDA·모델·특징·최종 튜닝 노트북, 보고서, 발표 자료)를 확인하고, 발표 평가를 더해 팀 점수를 냅니다. 팀원 평가용 학생별 보정 칸도 있습니다."
order: 320
visible: false
level: 3
group: repos
when: [final, end]
uses: [github, ipynb, excel]
status: ready
shot: project-check
shot_alt: "Four made-up team repos: marks for README, proposal, four notebooks, report and slides, the talk ratings from the teacher and the students, and the team scores 100, 86.6, 76.85 and 20, with notes such as 'Final tuning: not run' and 'no talk rating'."
file: project_check.py
run_stats:
  - { n: "16", label: "team repos" }
  - { n: "51", label: "students" }
  - { n: "1,120", label: "talk ratings" }
run_note: "Two real classes, December 2026: 66 notebooks and about 2,000 files. Fourteen of sixteen teams had every part; one had not presented."
needs: |
  Python 3, Git, and `pip install openpyxl` for the Project tab.
howto:
  - |
    Download `project_check.py`, `teachers.py` and the spec [ml-team-project.json](~/downloads/ml-team-project.json) into one folder. Change the spec's file names, points and words to your own project.
  - |
    Get the team repos into one folder with GitHub Classroom (a group assignment gives one repo per team). Export the presentation ratings from the [feedback app](~/tools/feedback-app/), with the participation list (student number and team).
  - |
    Run it, first without a FINAL sheet to see the marks:

    ```
    python project_check.py "team repos" ml-team-project.json --ratings ratings.csv --repos-like group
    python project_check.py "team repos" ml-team-project.json --ratings ratings.csv --members participation.csv --final FINAL_attendance_Data.xlsx --repos-like group
    ```

    With the team-member feedback form (Google Forms responses), add `--feedback responses.xlsx`. If one form serves two sections, add `--feedback-filter` with a word from the section answer, such as `--feedback-filter PM`. Run it again whenever more answers come in: your changes in the Project tab stay.
  - |
    Open the **Project** tab (a tab at the bottom of the workbook). Check the points and the notes, type over any number you disagree with. The **peer factor** comes from the Peer tab when you gave the feedback form; type your own over it where you know better (blank = 1, 0 = no project points, 1.1 = 10 % more, capped at 100).
howto_out: |
  `project_check.csv` next to the repos, or with `--final` a **Project** tab in your [final sheet](~/tools/final-sheet/) (backed up first) whose scores fill the FINAL tab's Proj column.
limits:
  - "It checks that the parts are there and were run, not that they are good. Your rating of the talk is where quality comes in, and you can change every mark."
  - "A file found only by what it says, not by its name, is noted \"check\"."
  - "Who did what is not in one team repo, since one student often pushes everything. Commits are listed per team for context only; the peer factor comes from what teammates say, and you can change it."
  - "Early in the feedback, one teammate's rating can decide a factor. Look at the number of ratings before you trust a low one."
  - "PDF and PowerPoint text is not read, only found. Reports in Word, HWPX, Markdown or a notebook are read to look for each member's role."
ko:
  shot_alt: |-
    가상 팀 저장소 4개. README, 제안서, 노트북 4개, 보고서, 발표 자료의 표시와 교사·학생의 발표 평가, 팀 점수 100, 86.6, 76.85, 20이 있고, '최종 튜닝: 실행 안 함', '발표 평가 없음' 같은 메모가 있습니다.
  run_note: |-
    2026년 12월, 실제 수업 2개: 노트북 66개, 파일 약 2,000개. 16팀 중 14팀이 모든 항목을 갖췄고, 1팀은 발표하지 않았습니다.
  run_labels:
    - "팀 저장소"
    - "학생"
    - "발표 평가"
  needs: |
    Python 3, Git, 그리고 Project 탭용 `pip install openpyxl`.
  howto_out: |
    저장소 옆의 `project_check.csv`. `--final`을 쓰면 [최종 성적 시트](~/tools/final-sheet/)에 **Project** 탭이 생기고(먼저 백업), 그 점수가 FINAL 탭의 Proj 열을 채웁니다.
  howto:
    - |
      `project_check.py`, `teachers.py`, 기준 파일 [ml-team-project.json](~/downloads/ml-team-project.json)을 한 폴더에 내려받으세요. 기준 파일의 파일 이름, 배점, 단어를 내 프로젝트에 맞게 바꾸세요.
    - |
      GitHub Classroom으로 팀 저장소를 한 폴더에 받으세요(그룹 과제는 팀마다 저장소가 하나입니다). [피드백 앱](~/tools/feedback-app/)에서 발표 평가와 참여 명단(학번과 팀)을 내보내세요.
    - |
      먼저 FINAL 시트 없이 실행해 표시를 확인하세요.

      ```
      python project_check.py "team repos" ml-team-project.json --ratings ratings.csv --repos-like group
      python project_check.py "team repos" ml-team-project.json --ratings ratings.csv --members participation.csv --final FINAL_attendance_Data.xlsx --repos-like group
      ```

      팀원 평가 설문(구글 설문 응답)이 있으면 `--feedback responses.xlsx`를 더하세요. 설문 하나로 두 분반을 받았다면 `--feedback-filter PM`처럼 분반 답에 있는 단어로 `--feedback-filter`를 더하세요. 응답이 더 들어올 때마다 다시 실행해도 Project 탭에서 고친 내용은 남습니다.
    - |
      **Project** 탭(엑셀 아래쪽)을 여세요. 점수와 메모를 확인하고, 동의하지 않는 숫자는 고쳐 쓰세요. 팀원 평가 설문을 주었다면 **peer factor**(동료 평가 계수)는 Peer 탭에서 옵니다. 더 잘 아는 경우에는 직접 입력하세요(빈칸 = 1, 0 = 프로젝트 점수 없음, 1.1 = 10% 더, 최대 100).
  limits:
    - |
      항목이 있고 실행되었는지만 확인하며, 잘했는지는 보지 않습니다. 질은 교사의 발표 평가에서 반영되고, 모든 표시를 바꿀 수 있습니다.
    - |
      이름이 아니라 내용으로만 찾은 파일은 "check"로 메모합니다.
    - |
      한 학생이 모두 올리는 일이 많아, 누가 무엇을 했는지는 팀 저장소만으로 알 수 없습니다. 팀별 커밋은 참고용입니다. 동료 평가 계수는 팀원의 답에서 나오며 바꿀 수 있습니다.
    - |
      응답이 적을 때는 팀원 한 명의 평가가 계수를 정할 수 있습니다. 낮은 계수를 믿기 전에 평가 수를 보세요.
    - |
      PDF와 파워포인트는 있는지만 보고 읽지 않습니다. 워드, HWPX, 마크다운, 노트북 보고서는 팀원별 역할을 찾으려고 읽습니다.
---
## Use it when

The teams have presented and the repos are in. Each one is laid out a little differently: notebooks in `Notebooks/`, in week folders, or one big `main.ipynb`; the report as HWPX, Word or PDF; the proposal named 제안서, Proposal or 계획서. Opening sixteen repos and ticking nine boxes each takes a long afternoon.

## How it marks a repo

For each item in the spec, in this order:

1. **By name**: a file whose path matches the item's words (`eda|탐색`, `final.?tun|최종`), with the right extension.
2. **By contents**: a notebook that does the step inside a bigger notebook (`GridSearchCV`, `.describe()`), or `.py` scripts instead of notebooks, or a proposal named something else.
3. **The points**: each part gets a share of its points from what is there, rounded to half a point:
   - a notebook: half for being there, more for having outputs (it was run), for the share of code cells, and for using the step's technique (`GridSearchCV` for tuning); never more than 60 % when it was not run;
   - `.py` scripts instead of notebooks: 85 %; a link only (Google Slides, Canva): 80 %;
   - a document: 60 % plus up to 40 % for its length;
   - nothing found: 0.

   You can still type `o`, `~` or `\` in a part (full, the `~` share, nothing), or any number.

The README counts as `o` when it has at least five lines that are not in your template. Slides can also be a Google Slides, Canva or Gamma link in a README. A demo app (Streamlit, Gradio, Flask, `app.py`) earns the spec's extra points.

## The talk score

The ratings export has one row per rater, team and criterion (1–5). The rater with the longest comments is taken as you. The talk score is your average × 60% + the students' average × 40%, full points at 4.5 of 5. All three numbers are cells in the Project tab.

## The Project tab

| Part | What it holds |
|---|---|
| Settings row | the `~` share, your weight, the "full at" rating, the cap |
| Team table | the marks (coloured), the talk ratings, extra work, points, talk points, team score, commits, authors, active weeks, notes |
| Student table | ID, name, team (your Team column first, then the participation list, then commits), commits, team score, **peer factor**, project score |

A student with commits in another team's repo, or with no team at all, gets a note.

### A student who did nothing

The student table has an **Inactive** column. It says `y` by itself when the teammates' average for that student is 1.5 or less, or when their comments say the student did nothing ("did nothing", "아무것도", "참여하지 않"…). An inactive student gets at most 30 % of the team score (a cell at the top), so the team's work does not carry them. Type `y` or `n` to decide yourself; reruns keep it.

Should the rest of the team lose points for not bringing that student in? The cell "teammates lose" is there, but it starts at 0, and we suggest leaving it: a student who stops coming is rarely something classmates can fix, and the team already did the missing share of the work.

## The Peer tab (team-member feedback)

The form asks each student to rate every teammate, themselves first, from 1 to 5, and to say whether they met deadlines, what they did and anything else. For each student the Peer tab shows:

| Column | What it holds |
|---|---|
| Ratings, Average, Lowest | the scores from teammates (their own rating is not counted) |
| Self | their rating of themselves, to compare |
| Not on time | how many teammates did not answer "yes" to the deadline question |
| Peer factor | max(lowest, min(1, average ÷ 3.5)): 3.5 or more keeps the full team score, 2 gives 57 %. "Full at" and "lowest" are cells at the top |
| What they did, Comments | what the teammates wrote |

Names are matched to your class list, and one answer counts as one team, so a student who had no team yet is placed in it. A student named with another team gets "check the team". When a student answered twice, the latest answer counts.

<!-- ko -->

## 이럴 때 쓰세요

발표가 끝났고 저장소도 모두 들어왔습니다. 구성은 팀마다 조금씩 다릅니다. 노트북이 `Notebooks/`에, 주차 폴더에, 또는 큰 `main.ipynb` 하나에 있고, 보고서는 HWPX, 워드, PDF이며, 제안서 이름은 제안서, Proposal, 계획서입니다. 저장소 16개를 열어 항목 9개씩 확인하면 오후가 다 갑니다.

## 저장소 채점 방법

기준 파일의 항목마다 이 순서로 봅니다.

1. **이름으로**: 경로가 항목의 단어(`eda|탐색`, `final.?tun|최종`)와 맞고 확장자가 맞는 파일
2. **내용으로**: 큰 노트북 안에서 그 단계를 한 경우(`GridSearchCV`, `.describe()`), 노트북 대신 `.py` 스크립트, 이름이 다른 제안서
3. **점수**: 있는 것에 따라 항목 점수의 일부를 받고, 0.5점 단위로 반올림합니다.
   - 노트북: 있으면 절반, 출력이 있으면(실행함) 더, 코드 셀 비율과 그 단계의 기법 사용(튜닝이면 `GridSearchCV`)에 따라 더. 실행하지 않았으면 60%를 넘지 않음
   - 노트북 대신 `.py` 스크립트: 85%. 링크만 있음(구글 슬라이드, Canva): 80%
   - 문서: 60%에 길이에 따라 최대 40%를 더함
   - 아무것도 없음: 0

   항목에 `o`, `~`, `\`(만점, `~` 비율, 0점)나 숫자를 직접 쓸 수도 있습니다.

README는 템플릿에 없는 줄이 다섯 줄 이상이면 `o`입니다. 발표 자료는 README의 구글 슬라이드, Canva, Gamma 링크여도 됩니다. 데모 앱(Streamlit, Gradio, Flask, `app.py`)은 기준 파일의 추가 점수를 받습니다.

## 발표 점수

평가 파일에는 평가자, 팀, 항목마다 한 줄씩 있습니다(1–5점). 의견을 가장 길게 쓴 사람을 교사로 봅니다. 발표 점수는 교사 평균 × 60% + 학생 평균 × 40%이고, 5점 중 4.5점이면 만점입니다. 세 숫자 모두 Project 탭의 셀입니다.

## Project 탭

| 부분 | 내용 |
|---|---|
| 설정 줄 | `~`의 비율, 교사 비중, 만점 기준 평점, 상한 |
| 팀 표 | 색으로 표시한 항목별 표시, 발표 평가, 추가 작업, 점수, 발표 점수, 팀 점수, 커밋, 작성자, 활동 주, 메모 |
| 학생 표 | 학번, 이름, 팀(내 Team 열, 참여 명단, 커밋 순서로 찾음), 커밋, 팀 점수, **peer factor**, 프로젝트 점수 |

다른 팀 저장소에 커밋이 있거나 팀이 없는 학생에게는 메모가 붙습니다.

### 아무것도 하지 않은 학생

학생 표에 **Inactive** 열이 있습니다. 팀원 평균이 1.5 이하이거나, 의견에 아무것도 하지 않았다는 말("did nothing", "아무것도", "참여하지 않" …)이 있으면 저절로 `y`가 됩니다. 이런 학생은 팀 점수의 최대 30%만 받습니다(위쪽 셀에서 변경). 팀의 노력에 얹혀 가지 않게 하려는 것입니다. `y`나 `n`을 직접 쓰면 다시 실행해도 남습니다.

그 학생을 참여시키지 못한 나머지 팀원의 점수도 깎아야 할까요? "teammates lose" 셀이 있지만 0에서 시작하고, 그대로 두기를 권합니다. 오지 않게 된 학생을 동료가 되돌리기는 어렵고, 팀은 이미 그 몫의 일까지 했습니다.

## Peer 탭 (팀원 평가)

설문에서 학생은 자신을 먼저, 이어서 모든 팀원을 1–5점으로 평가하고, 마감을 지켰는지, 무엇을 했는지, 그 밖의 의견을 씁니다. Peer 탭은 학생마다 다음을 보여 줍니다.

| 열 | 내용 |
|---|---|
| Ratings, Average, Lowest | 팀원이 준 점수(자기 평가는 제외) |
| Self | 비교용 자기 평가 |
| Not on time | 마감 질문에 "예"라고 답하지 않은 팀원 수 |
| Peer factor | max(최저값, min(1, 평균 ÷ 3.5)): 3.5 이상이면 팀 점수 전부, 2면 57%. 만점 기준과 최저값은 위쪽 셀 |
| What they did, Comments | 팀원이 쓴 내용 |

이름은 수강생 명단과 맞춥니다. 응답 하나를 한 팀으로 보므로, 아직 팀이 없던 학생도 그 팀에 들어갑니다. 다른 팀과 함께 이름이 나온 학생에게는 "check the team"이 붙습니다. 두 번 답한 학생은 마지막 답을 씁니다.
