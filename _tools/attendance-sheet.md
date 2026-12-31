---
title: "Attendance and grade sheet"
title_ko: "출석부 겸 성적표"
summary: "One standard sheet for the whole term: paste the roster, set the first class date, and the dates, counts, scores, colours and grades are already there."
summary_ko: "한 학기 전체를 위한 표준 시트입니다. 명단을 붙여넣고 첫 수업일만 정하면 날짜, 집계, 점수, 색, 등급이 모두 준비되어 있습니다."
order: 20
visible: true
level: 1
kind: template
group: attendance
when: [start, every-class, end]
uses: [excel]
status: ready
featured: true
shot: attendance-sheet
shot_alt: "The attendance sheet with eight made-up students: weeks 4 to 8 with homework and three class hours each, a greyed-out holiday week, the midterm block, and the total, absences, grade and given score on the right, all coloured."
file: attendance-template-3h.xlsx
sheet_copy:
  2h: "1_UByFIoNw_QjZI6qlDmpjnSYk7Us2WgyIv0Nl8oUSuc"
  3h: "1UUnM1dHcJoGBpS6hAwURcf0wBFT2-8ITbOdfrprr_cw"
  4h: "1smg9mC3QzLCAnMFNkDtNadDaNepmyrQQo51e-J5vn90"
limits:
  - "It cannot know your school's rules. The absence limit, the cost of a late, the grade cut-offs and the share of each grade are all settings: check them against your school's rules every term."
  - "The grade it suggests is a starting point. Relative grading quotas, make-up work and special cases are your decision; use the Override column."
  - "Excel and Google Sheets both open it, but it is built and tested for Google Sheets. Old Excel versions without `SUMPRODUCT` on text will not work."
  - "The file holds names and student numbers. Keep it in your own Drive and do not share it; share the Student view through `IMPORTRANGE` instead."
needs: |
  Google Sheets (recommended) or a recent Excel.
howto:
  - |
    **Get your copy** below: pick the class hours and make a Google Sheets copy, or download an `.xlsx` and open it in Google Sheets (see *Put a downloaded file in Google Drive*).
  - |
    **Setup tab:** paste the class info, type the **first class date**, and list the term's holidays. Every date in the sheet follows from these.
  - |
    **Attendance tab:** paste the roster from the school's sheet (department, year, ID, name).
  - |
    **Every class:** mark every hour (`.` present, `x` late, `/` absent, `e` excused) and each week's homework (`o`, `~`, `\`).
  - |
    **End of term:** type the exam scores, check the grade cut-offs against your school's caps, and use **Override** for special cases.
ko:
  shot_alt: |-
    가상 학생 8명의 출석부. 4-8주차의 과제와 주당 3시간 출석, 회색으로 처리한 휴일 주, 중간고사 묶음, 오른쪽에 합계, 결석, 등급, 부여 점수가 모두 색으로 표시되어 있습니다.
  needs: |
    구글 시트(권장) 또는 최신 엑셀.
  howto:
    - |
      아래에서 **사본을 만드세요.** 주당 시수를 고른 뒤 구글 시트 사본을 만들거나, `.xlsx`를 내려받아 구글 시트에서 여세요(*내려받은 파일을 구글 드라이브에 넣기* 참고).
    - |
      **Setup 탭:** 수업 정보를 붙여넣고 **첫 수업일**과 이번 학기 휴일을 입력하세요. 시트의 모든 날짜가 여기서 정해집니다.
    - |
      **Attendance 탭:** 학교 명단(학과, 학년, 학번, 이름)을 붙여넣으세요.
    - |
      **수업마다:** 모든 시간(`.` 출석, `x` 지각, `/` 결석, `e` 공결)과 주별 과제(`o`, `~`, `\`)를 표시하세요.
    - |
      **학기 말:** 시험 점수를 입력하고, 등급 기준 점수를 학교의 비율 제한과 비교하고, 특별한 경우에는 **Override**를 쓰세요.
  limits:
    - |
      학교 규정은 알지 못합니다. 결석 한도, 지각 감점, 등급 기준 점수, 등급별 비율은 모두 설정값입니다. 학기마다 학교 규정과 맞는지 확인하세요.
    - |
      제안하는 등급은 출발점입니다. 상대평가 비율, 보충 과제, 특별한 경우는 교사가 결정하고 Override 열에 적으세요.
    - |
      엑셀과 구글 시트에서 모두 열리지만 구글 시트에 맞춰 만들고 시험했습니다. 텍스트에 `SUMPRODUCT`를 쓸 수 없는 옛 엑셀에서는 작동하지 않습니다.
    - |
      이름과 학번이 들어 있는 파일입니다. 내 드라이브에만 두고 공유하지 마세요. 학생에게는 `IMPORTRANGE`로 Student view만 공유하세요.
---
## Use it when

Every school gives you a different attendance sheet, and turning it into one you can grade with takes an evening per class. This template is that work done once. The formulas and colours are already there for 80 students; at the end of term the totals, the given scores and the grade counts follow from the exam scores and your cut-offs.

## Get your copy

<!-- ko -->

## 이럴 때 쓰세요

학교마다 출석부 양식이 다르고, 성적을 낼 수 있는 시트로 바꾸는 데 수업마다 하루 저녁이 걸립니다. 이 템플릿은 그 일을 한 번에 끝내 둔 것입니다. 학생 80명분의 수식과 색이 이미 들어 있어, 학기 말에 시험 점수와 기준 점수만 넣으면 합계, 부여 점수, 등급별 인원이 나옵니다.

## 사본 만들기

<!-- all -->

{% include sheet-copy.html ids=page.sheet_copy %}

<!-- en -->

## Ready-made files

| File | For |
|---|---|
| [attendance-template-3h.xlsx]({{ '/downloads/attendance-template-3h.xlsx' | relative_url }}) | 3 class hours a week, homework inside each week (the usual one) |
| [attendance-template-3h-grouped.xlsx]({{ '/downloads/attendance-template-3h-grouped.xlsx' | relative_url }}) | **Version 2, grouped:** 15 weeks × 3 hours together, then 12 homework columns (`Wk1` …), then the midterm and final blocks, then the scores and the grade |
| [attendance-template-2h.xlsx]({{ '/downloads/attendance-template-2h.xlsx' | relative_url }}) | 2 class hours a week |
| [attendance-template-4h.xlsx]({{ '/downloads/attendance-template-4h.xlsx' | relative_url }}) | 4 class hours a week |
| [attendance-template-demo.xlsx]({{ '/downloads/attendance-template-demo.xlsx' | relative_url }}) | The 3-hour sheet filled with eight made-up students, to try things out |

## Or build your own

Choose the hours, the homework layout, the exam parts and the weights. Everything can still be changed later in the Setup tab.

<!-- ko -->

## 바로 쓰는 파일

| 파일 | 용도 |
|---|---|
| [attendance-template-3h.xlsx]({{ '/downloads/attendance-template-3h.xlsx' | relative_url }}) | 주 3시간, 주마다 과제 열 포함(가장 일반적) |
| [attendance-template-3h-grouped.xlsx]({{ '/downloads/attendance-template-3h-grouped.xlsx' | relative_url }}) | **버전 2, 모아 보기:** 15주 × 3시간을 한데 모으고, 이어서 과제 12열(`Wk1` …), 중간·기말, 점수, 등급 |
| [attendance-template-2h.xlsx]({{ '/downloads/attendance-template-2h.xlsx' | relative_url }}) | 주 2시간 |
| [attendance-template-4h.xlsx]({{ '/downloads/attendance-template-4h.xlsx' | relative_url }}) | 주 4시간 |
| [attendance-template-demo.xlsx]({{ '/downloads/attendance-template-demo.xlsx' | relative_url }}) | 가상 학생 8명이 채워진 3시간 시트, 시험용 |

## 직접 만들기

시수, 과제 배치, 시험 구성, 반영 비율을 고르세요. 나중에 Setup 탭에서 모두 바꿀 수 있습니다.

<!-- all -->

{% include sheet-builder.html %}

<!-- en -->

## Put a downloaded file in Google Drive

<p class="actions"><a class="btn ghost" href="https://drive.google.com/drive/my-drive">{% include t.html en="Open Google Drive" ko="구글 드라이브 열기" %} <span aria-hidden="true">↗</span></a></p>

1. In Google Drive choose **New → File upload** and pick the `.xlsx` file.
2. Right-click it and choose **Open with → Google Sheets**, then **File → Save as Google Sheets**. To have this done every time, turn on **Settings → Convert uploads** in Drive.
3. Rename the copy for the class, for example `2027-1 C++ (Tue) attendance`.

Already have the school's sheet open in Google Sheets? **File → Import → Upload → Insert new sheet(s)** adds the template's tabs next to it.

## Marks

The same marks as before, with two changes:
- `e` replaces `◆` because you can type it.
- The Korean keyboard slips are counted too.

| Mark | Meaning | Also counted |
|---|---|---|
| `.` | present | |
| `x` | late | `X`, `ㅌ` (x typed with the Korean keyboard on), `#` (as one school system writes it) |
| `/` | absent | |
| `e` | excused | `E`, `ㄷ`, `◆`, `♦` (old sheets keep working) |
| `o` | homework done | `O`, `ㅐ` |
| `~` | homework partly done | |
| `\` | homework missing | `₩` |

Mark **every** hour, present included. A blank means "not checked yet", and the **Blank** column counts blanks on dates that have passed. That catches the gaps the [attendance check]({{ '/tools/attendance-compare/' | relative_url }}) would otherwise find later.

## How it is laid out

- **Columns A–F stay frozen:** No, department, year, ID, name, and **Abs**, the number of hours absent. Abs turns yellow at the first absence, pink at half the limit and red at the limit, so it is visible however far you scroll.
- **Weeks 1–16:** a homework column, then one column per class hour. Week 8 and week 16 hold the exam parts, a note and the exam total instead of homework.
- **Row 6, the "kind" row,** says what each column is: `A` class hour, `H` homework, `MID` / `FIN` exam part, `N` note, `T` exam total, `-` not counted. The formulas count by kind, so homework and attendance can share a week without being mixed up. To cancel a class hour, change its kind to `-`.
- **Counts:** present, late, absent, excused, blank.
- **Raw and weighted scores:** attendance, homework, midterm, final, project, then a bonus column and the total.
- **Grade:** absences plus converted lates, the suggested grade, your override, the final grade, and the **given** score.

### Version 2: the grouped layout

Choose **Grouped (version 2)** under *Homework columns* in the builder, or take the ready-made grouped file. The same kind row, counts, scores and grade, in a different order:

1. **All class hours together**, week by week (`W1` hours 1–3, `W2` …, 15 weeks). This block has exactly the shape of a system export or of the [final sheet]({{ '/tools/final-sheet/' | relative_url }}), so a whole term of attendance pastes in at once.
2. **All homework together**: `Wk1`, `Wk2` …, as many as you set (12 by default).
3. **The exams**: midterm, then final, each with a **Ver** (version) column, its parts (for example quiz + code), a **Note** and the **Ttl** total.
4. **Counts, raw and weighted scores, total, grade**, as before.

## How the scores are worked out

| Score | Formula (settings in the Setup tab) |
|---|---|
| Attendance (raw) | class hours − absences × 1 − lates × 0.5 − excused × 0 |
| Homework (raw) | `o` × 2 + `~` × 1 |
| Each part (weighted) | raw ÷ full marks × weight |
| Total | the weighted parts + bonus |
| Absence limit | absences + ⌊lates ÷ 3⌋ ≥ ¼ of class hours → F |
| Grade | the highest grade whose **Min total** the total reaches |
| Given | the total stretched into the grade's band: a B+ between cut-offs 85 and 90 becomes 85–89 |

The grade table in Setup shows the count, the share and the running share for each grade. Type your school's caps in the last column, such as 30% for A grades, and a share over its cap turns red. Then move the cut-offs until it fits.

## Roster and Form tabs (week 1–2)

The [week-1 roster form](~/tools/roster-form/) collects each student's GitHub username, Classroom e-mail and KakaoTalk name. Paste its answers into the **Form** tab (or `IMPORTRANGE` them). The **Roster** tab lists every student in the Attendance order with: form ✓ or missing, the name to call them, GitHub, Classroom e-mail, KakaoTalk, whether they came in week 1, and what to fix (no form, a URL instead of a username, a GitHub account used by two students, sent twice). The Attendance tab's **GitHub** column fills itself from it; type over a cell to correct one. **Setup → Week-1 bonus points** adds a bonus to the Total of everyone who came in week 1 (0 = none).

## Letting students check their absences

The Abs column is next to the names so that *you* can see it while scrolling. Do not show or share the whole sheet: every student would see everyone's name, number and marks.

The **Student view** tab has only a masked ID (`2099****01`) and the counts. To share it:
1. Make a new Google Sheet.
2. Type `=IMPORTRANGE("this file's URL","Student view!A1:H83")` in A1.
3. Share that new sheet.

## Ideas for every term

- **Name a version** before each grading step (**File → Version history → Name current version**), so you can always go back.
- **Keep reasons out of the mark.** Put "excused: hospital note received 3/14" in the Note column or a cell comment, not in the mark cell.
- **Change settings, not formulas.** Weights, costs and full marks are cells in Setup. A number typed into a formula, like `× 0.385`, is easy to forget next term.
- **Run the [attendance check]({{ '/tools/attendance-compare/' | relative_url }}) before grading.** It reads the kind row, so it knows exactly which columns are class hours.

<!-- ko -->

## 내려받은 파일을 구글 드라이브에 넣기

<p class="actions"><a class="btn ghost" href="https://drive.google.com/drive/my-drive">구글 드라이브 열기 <span aria-hidden="true">↗</span></a></p>

1. 구글 드라이브에서 **새로 만들기 → 파일 업로드**를 누르고 `.xlsx` 파일을 고르세요.
2. 파일을 오른쪽 클릭해 **연결 앱 → Google 스프레드시트**를 고른 뒤 **파일 → Google Sheets로 저장**을 누르세요. 매번 자동으로 바꾸려면 드라이브 **설정 → 업로드 변환**을 켜세요.
3. 사본 이름을 수업에 맞게 바꾸세요. 예: `2027-1 C++ (화) 출석`.

학교 출석부가 이미 구글 시트에 열려 있나요? **파일 → 가져오기 → 업로드 → 새 시트 삽입**을 쓰면 템플릿 탭이 그 옆에 추가됩니다.

## 표시

예전과 같은 표시이며 두 가지가 다릅니다.
- `◆` 대신 키보드로 칠 수 있는 `e`를 씁니다.
- 한글 자판으로 잘못 친 글자도 셉니다.

| 표시 | 뜻 | 함께 세는 글자 |
|---|---|---|
| `.` | 출석 | |
| `x` | 지각 | `X`, `ㅌ`(한글 자판에서 친 x), `#`(어느 학교 시스템의 표시) |
| `/` | 결석 | |
| `e` | 공결 | `E`, `ㄷ`, `◆`, `♦`(예전 시트도 그대로 작동) |
| `o` | 과제 완료 | `O`, `ㅐ` |
| `~` | 과제 일부 완료 | |
| `\` | 과제 없음 | `₩` |

출석을 포함해 **모든** 시간을 표시하세요. 빈칸은 "아직 확인 안 함"이라는 뜻이고, **Blank** 열이 이미 지난 날짜의 빈칸을 셉니다. 이렇게 하면 나중에 [출석 대조]({{ '/tools/attendance-compare/' | relative_url }})에서 발견될 빈틈을 미리 잡습니다.

## 시트의 구성

- **A–F열은 고정**입니다: 번호, 학과, 학년, 학번, 이름, **Abs**(결석 시간 수). Abs는 첫 결석에 노랑, 한도의 절반에 분홍, 한도에 이르면 빨강이 되어 어디로 스크롤해도 보입니다.
- **1–16주차:** 과제 열 하나 뒤에 수업 시간마다 열이 하나씩 있습니다. 8주차와 16주차에는 과제 대신 시험 구성, 메모, 시험 합계가 있습니다.
- **6행("종류" 행)** 은 각 열이 무엇인지 알려 줍니다: `A` 수업 시간, `H` 과제, `MID` / `FIN` 시험, `N` 메모, `T` 시험 합계, `-` 세지 않음. 수식은 이 종류로 세므로 과제와 출석이 같은 주에 있어도 섞이지 않습니다. 휴강한 시간은 종류를 `-`로 바꾸세요.
- **개수:** 출석, 지각, 결석, 공결, 빈칸.
- **원점수와 반영 점수:** 출석, 과제, 중간, 기말, 프로젝트, 보너스 열, 합계.
- **등급:** 결석과 환산한 지각, 제안 등급, 내가 고친 등급, 최종 등급, **부여** 점수.

### 버전 2: 모아 보기 배치

위 만들기 도구의 *과제 열*에서 **모아 보기(버전 2)** 를 고르거나 준비된 grouped 파일을 받으세요. 종류 행, 개수, 점수, 등급은 같고 순서만 다릅니다.

1. **모든 수업 시간을 한데**, 주별로 놓습니다(`W1` 1–3시간, `W2` …, 15주). 시스템에서 내보낸 파일이나 [최종 성적 시트]({{ '/tools/final-sheet/' | relative_url }})와 모양이 같아 한 학기 출석을 한 번에 붙여넣을 수 있습니다.
2. **모든 과제를 한데**: `Wk1`, `Wk2` …, 정한 만큼(기본 12개).
3. **시험**: 중간, 기말. 각각 **Ver**(버전) 열, 구성(예: 필기 + 코드), **Note**, 합계 **Ttl**이 있습니다.
4. **개수, 원점수와 반영 점수, 합계, 등급**은 앞과 같습니다.

## 점수 계산

| 점수 | 수식(값은 Setup 탭에서 설정) |
|---|---|
| 출석(원점수) | 수업 시간 − 결석 × 1 − 지각 × 0.5 − 공결 × 0 |
| 과제(원점수) | `o` × 2 + `~` × 1 |
| 항목별 반영 점수 | 원점수 ÷ 만점 × 반영 비율 |
| 합계 | 반영 점수의 합 + 보너스 |
| 결석 한도 | 결석 + ⌊지각 ÷ 3⌋ ≥ 수업 시간의 ¼ → F |
| 등급 | 합계가 **Min total**을 넘는 가장 높은 등급 |
| 부여 점수 | 합계를 등급 구간에 맞게 늘린 값: 기준이 85와 90이면 B+는 85–89 |

Setup의 등급표는 등급별 인원, 비율, 누적 비율을 보여 줍니다. 마지막 열에 학교의 제한(예: A 30%)을 넣으면 넘는 비율이 빨강으로 바뀝니다. 맞을 때까지 기준 점수를 옮기세요.

## Roster 탭과 Form 탭 (1–2주차)

[1주차 명단 설문](~/tools/roster-form/)으로 학생의 깃허브 아이디, 클래스룸 이메일, 카카오톡 이름을 모읍니다. 응답을 **Form** 탭에 붙여넣거나 `IMPORTRANGE`로 연결하세요. **Roster** 탭은 출석부 순서대로 설문 제출 여부, 부를 이름, 깃허브, 클래스룸 이메일, 카카오톡, 1주차 출석 여부, 고칠 점(미제출, 아이디 대신 URL, 두 학생이 같은 깃허브 계정, 중복 제출)을 보여 줍니다. Attendance 탭의 **GitHub** 열은 여기서 저절로 채워지며, 고치려면 셀에 직접 입력하세요. **Setup → Week-1 bonus points**에 점수를 넣으면 1주차에 온 모든 학생의 합계에 더합니다(0 = 없음).

## 학생이 자기 결석을 확인하게 하기

Abs 열이 이름 옆에 있는 것은 *교사*가 스크롤하면서 보기 위해서입니다. 시트 전체를 보여 주거나 공유하지 마세요. 모든 학생이 서로의 이름, 학번, 표시를 보게 됩니다.

**Student view** 탭에는 가린 학번(`2099****01`)과 개수만 있습니다. 공유하는 방법:
1. 새 구글 시트를 만드세요.
2. A1에 `=IMPORTRANGE("이 파일의 URL","Student view!A1:H83")`를 입력하세요.
3. 그 새 시트를 공유하세요.

## 학기마다 도움이 되는 습관

- 채점 단계마다 **버전에 이름을 붙이세요**(**파일 → 버전 기록 → 현재 버전 이름 지정**). 언제든 되돌릴 수 있습니다.
- **사유를 표시 칸에 쓰지 마세요.** "공결: 3/14 진단서 받음" 같은 메모는 Note 열이나 셀 댓글에 적으세요.
- **수식이 아니라 설정을 바꾸세요.** 비율, 감점, 만점은 Setup의 셀입니다. 수식 안에 `× 0.385`처럼 적은 숫자는 다음 학기에 잊기 쉽습니다.
- **성적을 내기 전에 [출석 대조]({{ '/tools/attendance-compare/' | relative_url }})를 실행하세요.** 종류 행을 읽으므로 어느 열이 수업 시간인지 정확히 압니다.
