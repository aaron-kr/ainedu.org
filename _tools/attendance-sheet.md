---
title: "Attendance and grade sheet"
title_ko: "출석부 겸 성적표"
summary: "One standard sheet for the whole term: paste the roster, set the first class date, and the dates, counts, scores, colours and grades are already there."
summary_ko: "한 학기 전체를 위한 표준 시트입니다. 명단을 붙여넣고 첫 수업일만 정하면 날짜, 집계, 점수, 색, 등급이 모두 준비되어 있습니다."
order: 0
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
---
## Use it when

Every school gives you a different attendance sheet, and turning it into one you can grade with takes an evening per class. This template is that work done once. The formulas and colours are already there for 80 students; at the end of term the totals, the given scores and the grade counts follow from the exam scores and your cut-offs.

## Get your copy

{% include sheet-copy.html ids=page.sheet_copy %}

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

{% include sheet-builder.html %}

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
