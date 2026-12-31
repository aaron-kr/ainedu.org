# AI_LOG

A running record of every AI-assisted change to ainedu.org. Newest entry last.
Each entry says what was asked, what was kept, what was changed or rejected and
why, and what the AI got wrong that had to be caught. The private working copy
of the tools (`ainedu-tools`) keeps its own log.

---

## First version of the site — 2026-12-17

**Tool(s) used:** Claude Code (Opus 5.5) in VS Code. Jekyll 3.10 through the
`github-pages` gem, Ruby 3.4, Python 3.14, Pillow, headless Chrome.

**What I asked for:** A GitHub Pages site for ainedu.org (a push rebuilds it, no
accounts) in the style of a Gemini design and slide deck I made: orange accents,
sans-serif type, the forklift picture in the hero, a little in common with my
other sites. Pages: a home page that explains and promotes; the tools we made
(and good ones by others) with usage, examples and screenshots, one page per
tool if possible; an archive with a picture and a short explanation of each; best
practices from the Korean and US guidelines for teachers and students; links to
courses.aaron.kr and pailab.io. Build it in the tools repo if that is safe,
otherwise in a new repo, and write other suggestions in SITE-DESIGN.md.

**What I kept as-is:** The look of the Gemini design (orange on near-black and
off-white, sans-serif headings), the forklift picture and the deck's message
("don't bring a forklift to the gym"), GitHub Pages with no accounts, and the
English/Korean switch and dark mode used on my other sites.

**What I changed or rejected, and why:**
- **A separate repository.** The tools repo holds answer keys and real course
  details, so the site lives in `ainedu.org` and a script
  (`ainedu-tools/scripts/export_public.py`) copies only shareable tools across. It
  stops if a file still contains a private name, path or course code.
- **Screenshots from real runs, not mock-ups.** A script makes a made-up class
  (`downloads/make_demo_data.py`: `demo-aspen` … `demo-oak`, ID block `2099…`),
  the notebooks are run on it, and the pictures are drawn from their actual
  output. Four tools that cannot run that way show labelled illustrations; three
  web apps show their live pages.
- **Two figures in the slide deck were wrong and were corrected on the site.**
  The maths study (Bastani et al., PNAS 2025): an ordinary chatbot raised
  practice scores by 48% and lowered exam scores by 17%; a tutor-style AI raised
  practice by 127% with about the same exam result. The consulting study
  (Dell'Acqua et al.): 19 *percentage points* less likely to be right outside the
  AI's frontier, not 19%. The deck itself is not published.
- **The AI graders are listed but not shared.** The 2026 Korean university
  guideline (p. 13) says not to enter student submissions or exam questions into
  AI tools. Their pages say why, and one of them records that it gave marks for
  work that had been cut off and never sent.
- **The US Department of Education site refused automated reading.** The US
  rows on the Guidelines page are based on news reports, and the page says so.

**Something the AI got wrong that I had to catch:**
1. Running the repo scanner on the made-up class showed every student marked as
   behind. Two patterns for the same file (`*ch1*`, `*chp1*`) counted as two
   expected files. The expected files are now a setting, and the tool page lists
   this as a limit.
2. A notebook hung on `plt.show()` with no window to show it in. Rerun with a
   non-interactive backend.
3. `jekyll serve` failed on Ruby 3.4 (WEBrick is no longer included); `webrick`
   was added to the Gemfile.
4. It first read a clipped phone screenshot as a layout bug. Headless Chrome will
   not go below about 500 px; measured in a 390 px frame, the layout was fine.
5. Visual review found three of its own mistakes: the teacher and student pages
   were centred instead of aligned with the header; backticks in the tool limits
   were shown as literal backticks; ready tools showed "Download" twice.

## Categories, filters, the attendance check, and two new guides — 2026-12-17

**Tool(s) used:** Claude Code (Opus 5.5) in VS Code. Python 3.14 with openpyxl,
xlrd and pdfplumber; Jekyll; headless Chrome.

**What I asked for:** Put the tools into categories (GitHub repos, Google
Classroom, attendance, homework …) in the order I would use them in a term, with
filters by use. Build an attendance check first: compare my own attendance files
(the reference) with each school system's export, list every mark that does not
match and which side it is on, anonymise the data on the way, and save something
like a coloured spreadsheet. Split the teacher guide into "building things" and
"grading things". On the student page, contrast deeper learning with cognitive
offloading, say what to try before asking AI and how to ask it (step by step,
explained like to a middle-schooler, with a concept check at the end). Add AI
logs and code quality, accessibility and security/privacy audits to the best
practices. Apply the MIT and CC BY 4.0 licences, write the go-live steps in their
own file, list the US Department of Education PDFs to download by hand, and
start this log.

**What I kept as-is:** The page layout, the made-up class, the export guard, and
the held status of the AI graders. My notation for attendance (`.` present, `x`
late, `/` absent, `e` or `♦` excused) is what the tool reads.

**What I changed or rejected, and why:**
- **Seven categories in term order**: attendance (from week 1), Google
  Classroom, GitHub repos (weekly), homework grading, tests and exams, feedback,
  privacy. Each tool also says when in the term it is used. The Tools page
  filters by category and time, the Archive also by status, and a filter can be
  opened from a link (`/tools/?group=exams`).
- **The attendance check reads each system's own layout** instead of asking me to
  reformat exports: period-split grids, circle marks, a PDF, one code string per
  student, and a printed form. Columns in my files without a date get the day
  that agrees best with the system, keeping their order; the Summary sheet lists
  every column, its date, how it was found and how well it fits, and marks the
  doubtful ones. It writes two workbooks, one with names for me and one with
  codes to share.
- **The public copy names the layouts by shape** (`six_cells`, `circles`,
  `pdf_grid`, `code_string`, `print_form`), not by school. The made-up class now
  includes an attendance example with six planted differences and one student
  in only one roster; the tool must report exactly those, and its output is the
  tool page's picture.
- **Teacher guide in two parts**: "Teaching and grading" (with grading in order:
  attendance, submissions, exams, feedback) and a new page, "Building tools with
  AI": the AI log, a made-up class, and three audit check lists.
- **Licences**: `LICENSE` (MIT, code) and `LICENSE-CONTENT.md` (CC BY 4.0, text
  and pictures). The hero image is included, flagged in GO-LIVE.md as a choice.
- **GO-LIVE.md**: privacy checks, going public, Pages, the domain's DNS records,
  and what to check on the live site.

**Something the AI got wrong that I had to catch:**
1. **Student data reached the AI's screen four times** while it worked out the
   layout of the real files, through gaps in its own masking script: short names
   counted as "short marks"; a PDF cell holding department, name and number
   together; a name containing a syllable that was on its list of header words;
   and phone numbers read as dates. Nothing was written to any file. Each gap was
   closed before the next file was opened, and the lesson is on the Building page:
   hide any cell that *contains* an ID, not only cells that *are* one.
2. Its first date-fitting put one class a week off for five columns, because it
   forced every column onto a later date than the one before; that class splits
   a day over two columns. Allowing neighbours to share a date then let two
   separate weeks share one. The rule now uses the distance between the columns.
3. Its "too few marks to date this column" rule counted the overlap with the
   system rather than my own marks, and dropped a correct date on a day the
   system had recorded nothing.
4. The anonymous codes skipped numbers, because a student in two classes was
   coded twice. Codes are now one per student.
5. It wrote "one in twelve men" for colour blindness, a figure for people of
   European descent, on a page for Korean classrooms, without checking. Reworded
   without a number.
6. It put `\"` inside a Liquid include parameter, which Liquid does not
   understand. Rewritten with the link outside the translated text.
7. The export guard stopped the public copy of the attendance check because a
   usage example still named a class at one university. The guard worked; the
   example now says `ClassA`.
8. Found while writing GO-LIVE.md: the first commit has my personal email as its
   author. Making the repository public would publish it. Not yet changed: a
   history rewrite is my decision.

## The US originals, and going live — 2026-12-17

**Tool(s) used:** Claude Code (Opus 5.5), pdfplumber, Jekyll, gh CLI.

**What I asked for:** I downloaded the US documents the site needed (some over 70
pages). Read them, update the best practices with notes on the references, then
delete the PDFs. Push, and make the site live. Also: would switching my git
email to a private one hurt my GitHub contribution graph?

**What I kept as-is:** The Korean guideline as the main reference; the US
documents are marked "US" and explained as the direction of US policy, not a rule
for teachers in Korea.

**What I changed or rejected, and why:**
- **The US rows on the Guidelines page now rest on the originals**, not news
  reports: the Dear Colleague Letter, the proposed and final AI priorities
  (FR 2025-13650, 2026-07087), Executive Order 14277, the NEA's comments, and the
  2023 report and 2024 toolkit (recommendations, assessment, privacy and risk
  sections). Each row links to an official copy. Two Federal Register documents
  about career pathways were skimmed and left out: AI appears in them only in
  passing.
- **New points on the pages:** students should "learn with – rather than
  exclusively from – AI" (student page); AI should be an electric bike, not a
  robot vacuum, and can take the simpler parts of grading with humans in the loop
  (home and teacher pages); the toolkit names cheating detection and face-recognition
  attendance as high-risk uses (teacher page, attendance app); FERPA for US
  teachers. When commenters asked for privacy rules in the final priority, the
  Department left them to states and districts; the table says so.
- **The PDFs are deleted** and were never committed; SITE-DESIGN.md lists what
  was read and where it is used.
- **Email:** a commit counts toward the graph if its author email is any verified
  address on the account, and the no-reply address always is. Switching does not
  affect the graph or the other repositories. Done for this repository only: its
  history was rewritten to the no-reply address before going public.
- **Live at aaron-kr.github.io/ainedu.org** (`baseurl: /ainedu.org`) until the
  domain points here.

**Something the AI got wrong that I had to catch:**
1. The Federal Register pages are printed in three columns, and the first text
   extraction interleaved them into nonsense. Re-extracted column by column
   before quoting anything.
2. It first ran the extractor in Python's isolated mode, which also hid the
   installed PDF library. Rerun with `-P`, which still keeps the download folder
   off the import path.
3. Checking the links, federalregister.gov switched to a bot-check page after a
   few requests, and ed.gov and regulations.gov refuse scripts. Those links are
   built from the documents' own numbers; check them once in a browser.

## A standard attendance and grade sheet — 2026-12-18

**Tool(s) used:** Claude Code (Opus 5.5), ExcelJS, HyperFormula 2.7 (testing only),
the claude.ai Google Drive and Sheets connectors (one test upload), Chrome headless.

**What I asked for:** Tips on standardising my attendance sheets, and a 16-week
template (3 hours + 1 homework a week, exams in weeks 8 and 16, my formulas and
colours, a total-absences column by the names) where I only paste class info and
the roster and set the start date. A tool page for it in first place, built for
Google Drive.

**What I kept as-is:** My marks (`. x / o ~ \`), my colours for marks, totals and
grades, the Q/C/Note/Ttl exam blocks, the raw → weighted → given → grade order,
and the homework column at the start of each week.

**What I changed or rejected, and why:**
- The AI read five of my end-of-term sheets with names, IDs and GitHub columns
  masked (formulas, headers, colour rules and anonymous total/given/grade
  triples only).
- Excused is now `e`, which I can type; `◆` and `♦` still count. Korean-keyboard
  slips (`ㅌ ㄷ ㅐ`) count, and so does `#` for late.
- A "kind" row replaces relying on unique symbols, so formulas never mix homework
  and attendance and a cancelled hour is just `-`.
- Weights, costs, full marks and the absence limit are Setup cells. My old sheets
  had them typed into formulas, and they differed between classes (excused cost
  0, 0.25 or 0.75).
- New: a Blank count for unmarked hours on past dates, holiday highlighting, the
  absence-limit F, a grade table with counts against caps, an Override column,
  and a Student view with masked IDs.
- Rejected a Google "Save to Drive" button: it needs an API key and sign-in,
  and Google retired the old widget. The page explains the upload, and a
  "Make a copy" button appears once a public blank copy exists.

**Something the AI got wrong that I had to catch:**
1. Its first test said every score was 0. That was its own test harness (a
   sparse array turned into an empty sheet), not the template. It found and
   fixed this before trusting any number.
2. With "no homework" the homework weight stayed at 40, so nobody could pass 60.
   Now the weight moves to the exams.
3. `0.##` showed "12." in Google Sheets; it is now the General format.
4. Running the export script with `--help` treated it as an output folder and
   wrote a stray copy; deleted.

**Follow-up, same day:** I asked for a 2/3/4-hour choice on the copy button, the
hero picture, featured tools and a search on the 404 page, and why the local
preview moved to `localhost:4000/ainedu.org`. The three blank templates are now
public, view-only Google Sheets in my Drive behind a "Make a copy" button. The
sub-folder comes from `baseurl: /ainedu.org`, which the GitHub preview address
needs. `_config.local.yml` serves at the root locally, and GO-LIVE step 5 now
covers Dreamhost and switching `baseurl` back to `""`. The AI's first chooser
showed one button reading "2,3,4 hours": Jekyll's Liquid does not allow a filter
inside a `for` tag. It caught this in its own screenshot.

## Pre-archive clean-up and an Archiving category — 2026-12-22

**Tool(s) used:** Claude Code (Opus 5.5), Python 3.14, Pillow, Jekyll, headless Chrome.

**What I asked for:** A tool for after grades are in: scan a term's folder for
node_modules, caches and oversized photos, let me edit the list before anything
is removed, clean up, and ZIP each class or the whole term for years of storage.

**What I kept as-is:** The page layout, the export guard, and pictures from real
runs on made-up data.

**What I changed or rejected, and why:**
- **New category, Archiving** ("after grades are in"), between Feedback and
  Privacy, so the term order still reads top to bottom.
- **Tool page `pre-archive-cleanup`**, with the script and a notebook in
  `downloads/`. The picture comes from `scripts/shot_archive.py`, which builds a
  made-up term (six web repos with node_modules, four Visual Studio projects, a
  week of homework photos with the Google Drive ZIP beside them) and runs `scan`.
- The page says plainly that deletions skip the Recycle Bin and that the plan
  file holds student paths.

**Something the AI got wrong that I had to catch:**
1. The export guard stopped the public copy because the example path contained
   `Classes/`. The example now says `D:/Teaching/…`.
2. See the ainedu-tools log for the tool's own fixes (Visual Studio folders,
   re-encoding on a second run).

## Excuse finder; safer duplicates in the clean-up — 2026-12-22

**Tool(s) used:** Claude Code (Opus 5.5), Python 3.14, openpyxl, Jekyll, headless Chrome.

**What I asked for:** A tool to go back through a term's KakaoTalk chats and
email and confirm excused absences, which usually takes me hours; a local Gmail
script like the Classroom collector.

**What I changed or rejected, and why:**
- **Tool page `excuse-finder`** in Attendance, before the attendance check, with
  `excuse_finder.py` and `gmail_fetch.py` in `downloads/`. The picture comes from
  `scripts/shot_excuses.py` (three made-up chats in the KakaoTalk export format).
- The page reports how it did on one real term, checked against a full reading:
  12 of 12 requests, one false alarm, one photo-only message missed.
- **Pre-archive clean-up**: duplicates are now dropped only inside one repo. In a
  real term many "duplicates" were the same file in different students' repos or
  in a midterm and a final snapshot of the class. The page explains why, and that
  sign-in files are now reported.

**Something the AI got wrong that I had to catch:**
1. Drawing the picture showed "November 4 and 5" giving only 4 November; the
   follow-on day was read only after day-first dates. Fixed before publishing.
2. See the ainedu-tools log for the parser's other first-version mistakes and for
   two moments when student identifiers reached the AI's screen.

## Archive READMEs and checksums — 2026-12-22 (afternoon)

**What I asked for:** a README and summary with each archive, and the loose top-level
files copied rather than left for a whole-term ZIP nobody makes.

**What the AI did:** re-exported `pre_archive_cleanup.py` (new `summarize` step: a README
inside each ZIP, `ARCHIVE-SUMMARY.md`, `checksums.sha256`, loose files copied) and
`gmail_fetch.py` (prints the exact `pip install` line when a library is missing), and
described the summary on the tool page.

**Something the AI got wrong that I had to catch:** the export guard stopped the
clean-up script: the checksum example in the summary used a real class's ZIP name.
It now uses the first ZIP actually written.

## Classroom collector: several classes, files named by student — 2026-12-22 (evening)

**What I asked for:** run the collector on several classes at once, with the classes
given as one entry whose fields are lists, and an output folder per class. My
downloaded Classroom folders could not be matched to students without reading the
pictures, which I did not want.

**What the AI did:** the collector now takes a list of classes, a single class, or one
entry of parallel lists (single values apply to all); `output_path` per class; and
`"save_files": true` downloads each submitted file named `학번_이름_<original name>`,
using who Classroom says submitted it, so no OCR. One more read-only permission
(student emails, for the 학번) means one new sign-in.

**Not checked yet:** a real run against Classroom; the list handling and the naming
were tested offline on my real config shape.

## Forms homework check; Classroom collector matches the roster — 2026-12-22 (night)

**What I asked for:** a completion check for Google Forms homework quizzes (who and
when, after 1 Sept; half credit for a last score of half or less or a month late),
mapped to student numbers for the gradebook; and a way to match Classroom accounts
(odd and toy names) to the roster.

**What the AI did:** `forms_homework_check.py` (new page, made-up screenshot): roster
order from the attendance export, typed-number fixes (number typed in the Name box,
one wrong digit, two swapped, close name: only when exactly one student fits, and
listed), an `id_fixes.csv` to fill in once, guessed due dates in `quiz_settings.csv`.
On my two real classes about 1 in 20 submissions needed a fix by hand. The collector
now saves each assignment's instructions and writes a roster match and a grade table
by 학번, with an `account_map.csv` for the accounts it cannot match.

## "How to use it" box on every tool page — 2026-12-22 (late)

**What I asked for:** the tool pages did not say clearly how to run a tool after
downloading it. A clearly marked box on every page, in a second accent colour that
goes with the yellow, all pages in the same format; and on the attendance check,
which side of a differing cell is mine and which is the system's, and what `m` means.

**What the AI did:** a teal box (border, 10% fill, rounded) under every screenshot,
built from new front matter (`needs`, `howto`, …) so all 20 shared tools follow one
order; running steps moved out of the page bodies; the old "How to run it" section
removed. The attendance check page now says left of the bar = your file, right = the
system, explains `m` (partly absent), and the workbook's grid and Summary say so too.

**Checked:** site build; every shared page has the box; light and dark screenshots;
the changed attendance check run on the made-up class.

## Purple How-to box, teal Example run, notebook homework check — 2026-12-22 (evening)

**What I asked for:** purple (like courses.aaron.kr) for the How to use it box; teal for
something else, such as real run figures above the download button with larger numbers;
statistics collected automatically so pages can show real runs; and a notebook homework
checker.

**What the AI did:** purple box (`#ddd7ff` light), teal *Example run* strip from new
`run_stats` front matter, filled in only where a real run exists (Forms check, excuse
finder, clean-up, collector, notebook check); a line in each How-to box saying where run
statistics go. New page and made-up screenshot for `ipynb_homework_check.py`.

**Checked:** build, light and dark screenshots, the made-up run (every planted case got
its intended mark).

## Final sheet page, attendance check version 2, grouped template — 2026-12-22 (night)

**Tool(s) used:** Claude Code (Opus 5.5), Python, Node + ExcelJS, headless Chrome.
**What I asked for:** a version 2 of the attendance check ("update absences": any non-absent
mark wins; blue = change the system, red = update my sheet) next to version 1 on the same page,
a final grading sheet tool, a grouped (version 2) attendance template with attendance, then
homework, then tests, then points, %, grade; real stats on the pages.
**What I kept as-is:** version 1 of the check (still the default) and the weekly template.
**What I changed or rejected, and why:**
- `_tools/attendance-compare.md`: one page, one tool, a flag (`--mode update`) and a
  "Version 2: update absences" section with the colour table; run stats from the real run.
- New `_tools/final-sheet.md` (order 3.5) + `scripts/shot_final.py` (real run on the made-up
  class; points/total/grade worked out in the script with the sheet's default settings because
  the workbook holds formulas) + `downloads/final_sheet.py`.
- `assets/js/attendance-template.js`: `homework: 'grouped'` + `hwCount`; builder option and
  homework-count field; ready-made `attendance-template-3h-grouped.xlsx` (checked in Excel:
  45 hours, 12 homework, two exam blocks, totals and grade, no errors).
- Collector run stats: the first full real run took 168 minutes.
**Something the AI got wrong that I had to catch:** the export guard caught "WKU" in a code
comment and "ut-" in "cut-offs"; both reworded.

## Final-sheet colours and the SQL exam grader — 2026-12-22 (evening)

**Tool(s) used:** Claude Code (Opus 5.5), Python 3.14, Chrome headless, MariaDB 11.4 (local, for the picture).
**What I asked for:** conditional colours in the final sheets and the tool; a grader for SQL practicals
(file in the right folder, runs, right results, screenshots) and for weekly SQL homework; update both repos.
**What I changed or rejected, and why:**
- `_tools/final-sheet.md`: the colour scheme (marks by background, changes as blue / red bold text,
  banded total and grade, zebra rows, week lines), a section on `--keep-edits` / `--restyle` for a file
  you already edited, `"manual": true` tests, account fixes correcting the GitHub column.
  `scripts/shot_final.py` redraws the picture with the new look; `downloads/final_sheet.py` updated.
- New `_tools/sql-exam-grader.md` (exams group, order 14.5) with real run stats from one class,
  `downloads/sql_grade.py` and a made-up demo exam (`demo-shop.json` / `.sql`); the real specs are answer
  keys and stay private. `scripts/shot_sql.py` grades five made-up repos with typical mistakes.
- The demo picture showed an UPDATE without WHERE still getting full marks on its own question;
  the demo spec now also checks that only one row changed.
- SITE-DESIGN: the script-tool picture scripts.
**Something the AI got wrong that I had to catch:** the export guard stopped `sql_grade.py` on
"users/privileges/files" (looks like a path); reworded.

## Grade check, team project check, final-sheet layout — 2026-12-22 (night)

**Tool(s) used:** Claude Code (Opus 5.5), Python 3.14, Excel (recalculating copies), Chrome headless.
**What I asked for:** a tool to check grade distributions and scores that do not fit (cheating signs);
a way to score team projects (repo parts + presentation ratings, generously, same score per team until
the team-member feedback is in); names and GitHub accounts in the same final sheet; `\` for missing
homework; 0 in red when nothing was submitted.
**What I changed or rejected, and why:**
- New `_tools/grade-check.md` (exams, order 14.7) and `_tools/project-check.md` (repos, order 10.5),
  with `downloads/grade_check.py`, `project_check.py`, `ml-team-project.json` and `teachers.py`
  (the teacher's own accounts are never counted as students; the real account names stay in the private config).
- `scripts/shot_grades.py` draws both pictures from real runs on made-up data.
- `_tools/final-sheet.md`: the GitHub column, `\` for missing homework, red zeros, and `--rebuild`.
**Something the AI got wrong that I had to catch:** the first project tab wrote its header one row
too low, so the first team overwrote the points row; found when the recalculated scores came out wrong.


## Final sheet curve and project columns; team-member feedback — 2026-12-23
**What I asked for:** an optional curve in the final sheet, the parts of a team project as editable columns,
and the team-member feedback form turned into peer factors.
**What changed:** /tools/final-sheet/ explains the Project columns, the Curved column and the curve settings
(points for everyone; multiply, then add) and the 상대평가 reminder in row 1. /tools/project-check/ has the
`--feedback` option and a section on the Peer tab. Downloads refreshed from the private tools repo.
**Something the AI got wrong that I had to catch:** see the tools repo log for this date (a rebuild bug with
array formulas and blank cells, fixed before anything was published).

## Project tab explained, project points, two new tools — 2026-12-23 (afternoon)
**Tool(s) used:** Claude Code (Opus 5.5).
**What I asked for:** make it clear that the project is a tab at the bottom of the workbook; real points per
project part; students who did nothing should not profit; Settings in blocks; borders; a GitHub Discussions
checker I can reuse in other classes.
**What I changed or rejected, and why:**
- `final-sheet.md`: the Project row now points to the bottom tab; new sections *The project tab* and *Settings
  and borders*; `project` setting; rebuild keeps old Settings values.
- `project-check.md`: points per part (outputs, code cells, technique, length) instead of o/~/\; the Inactive
  rule (at most 30 % of the team score); "teammates lose" explained and left at 0.
- New pages `discussions-check.md` and `score-tab.md` with downloads. No screenshot yet: the tool layout now
  skips the figure when a page has no `shot:`.
- Export guard stopped `discussions_check.py` on a personal domain name in a comment; the comment was made
  generic in the source tool.
**Something the AI got wrong that I had to catch:** none recorded on the site side.

## Extra points, floor, last change wins; peer activity page — 2026-12-23 (evening)
**Tool(s) used:** Claude Code (Opus 5.5).
**What I asked for:** reply bonus instead of a 2-replies rule; no grade below C0; weights changed in one place
only; a check of peer-review issues and pull requests across team repos.
**What I changed or rejected, and why:**
- `final-sheet.md`: Extra column, floor (`floor` setting and Curve cell), "last change wins" replaces the
  "old Settings values win" warning; `extra` and `floor` in the settings table.
- `discussions-check.md`: `--min-parts`, `--reply-bonus`, `--bonus-csv`, and why we switched.
- New `peer-activity.md` + `downloads/peer_activity.py` (no screenshot yet).
**Something the AI got wrong that I had to catch:** none on the site side.

## /live/ classroom check-ins — 2026-12-23 (night)
**Tool(s) used:** Claude Code (Opus 5.5).
**What I asked for:** a no-paper weekly routine (entrance quiz, homework check, exit ticket by QR).
**What I changed or rejected, and why:** built on the course site (not here); the tools repo documents how its
homework CSV feeds the FINAL workbook. No site page yet — after the first real classes.
**Something the AI got wrong that I had to catch:** none yet.

## Pictures, categories and "works with" pills — 2026-12-23 (night)
**Tool(s) used:** Claude Code (Opus 5.5).
**What I asked for:** pictures for Score tab, Discussions check and Peer activity; Discussions check under GitHub
repos; where does team repo statistics belong; pills that say where each tool is used (GitHub, Classroom, PHP…).
**What I changed or rejected, and why:**
- `scripts/shot_more.py`: three illustration shots from made-up students, with the tools' own columns and colours
  (these tools read live GitHub data or a real final sheet, so they are labelled illustrations).
- Discussions check and Team repo statistics moved to GitHub repos, next to the other team-project tools.
- New `uses:` front matter + `_data/uses.yml` (15 places), pills on cards and tool pages, a "Works with" filter.
- No separate pull-request tool: the peer activity check already counts PRs (and issues) per student.
**Something the AI got wrong that I had to catch:** the first peer-activity picture wrapped account names; fixed.

## Week-1 roster form, Roster tab, pull request mode — 2026-12-23 (late night)
**Tool(s) used:** Claude Code (Opus 5.5), Node + ExcelJS, Excel (formula check).
**What I asked for:** a standard roster form for week 1–2 (student number, GitHub, Classroom e-mail, KakaoTalk
name), added to the attendance template, with a bonus for coming in week 1; make it clear that the peer
activity check also counts pull requests, and let me count one or the other.
**What I changed or rejected, and why:**
- New tool page `roster-form` + `downloads/roster_form.gs`: an Apps Script that creates a validated Google Form
  and response sheet per class (Google Forms cannot be made from a template file, so a script is the repeatable way).
- Attendance template: **Form** tab (paste or IMPORTRANGE the answers; checks each row) and **Roster** tab (form
  ✓ / missing, GitHub, Classroom e-mail, KakaoTalk, came in week 1, problems); the GitHub column fills from it;
  Setup → Week-1 bonus points (0 = off). All five ready-made files rebuilt; the demo has made-up answers with
  four kinds of mistakes to show the checks.
- Peer activity: renamed "Peer activity and pull request check"; `--count issues|prs|both|either` sets a Peer mark.
**Something the AI got wrong that I had to catch:** the first demo build wrote the sample answers below the check
rows and blanked the GitHub column; found in the Excel check and fixed before publishing.
**Not checked:** the Google Sheets copies linked on the attendance page are older and do not have the new tabs
yet; the form script has not been run in a Google account.

## "Accepted, nothing done" homework mark — 2026-12-23 (late night)

- Asked: a separate mark for students who accepted a notebook assignment but never ran or typed anything, instead of the same pink `\` as no submission.
- Done: the notebook homework check now writes `|` for "notebook there, nothing run, nothing typed" (`\` is only "no notebook"). The final sheet shows `|` in yellow and counts it with a new Settings value, *Homework | points* (0.5 by default). Tool pages updated.
- Checked: re-run on two classes with the hand-edited final sheets refreshed in place (backups first); grades moved up for a few students, none down.

## Run instructions, sample settings, Templates tab — 2026-12-23 (late night)

- Asked: the tool pages say "download and run" but not where to run it; a small settings file per tool instead of one big one; Git Bash errors with the archive tool; a picture for the roster form; a Templates tab next to Tools, and an Archive with everything grouped the same way.
- Done: a standard "open a terminal in the folder where you saved the file" step on every script page (with `cd` for Git Bash, PowerShell and Mac, and the backslash trap), a new *Running a tool* page with the common errors, 12 one-tool sample settings files with a **Sample settings** button (saved under the name the tool reads), `/templates/` (attendance sheet, roster form), `/archive/` grouped by category with a Tools / Templates filter, an illustrated roster form picture. Fixed a crash at the end of the archive tool's `scan` (it counted the plan wrongly when writing run statistics; the plan itself was fine) and the apply step's plan path.
- Checked: site build, the pages in a browser, the archive scan on a real class folder (no names printed).

## Standard answer sheets, FINAL HOMEWORK CALL notices — 2026-12-24

- Asked: keep all three SnapScore answer-sheet layouts as standards with easy access from the site; a strict week-14 final homework deadline with notices for slides, e-mail and KakaoTalk.
- Done: two new templates (*Standard answer sheets*: three blank PDFs with a bubbled 10-digit student number; *FINAL HOMEWORK CALL notices*: the English/Korean texts as a download), card pictures made from the PDFs and from a course schedule's week-14 box, and a `shot_kind: file` caption ("The files themselves, as they print").
- Checked: site build, both pages in a browser; the PDFs are rendered by the same generator SnapScore reads them with (snapscore ADR-0014).


## "Want an AI teaching assistant?" link — 2026-12-30

- Asked: point teachers to the Teacher's Assistant template as the first step.
- Done: one line under "Where do you want to start?" linking `github.com/aaron-kr/teachers-assistant` (English + Korean).
- Checked: site build.

## File audit — 2026-12-31

- Asked: a duplicate checker / file auditor that is straightforward and easy to use.
- Done: new tool page and download *File audit* in Archiving (`scan`, `move`, `undo`, `compare`); picture from a made-up folder (`scripts/shot_file_audit.py`).
- Checked: tests on made-up folders (Korean names, very long paths, hard links, a list saved by Excel in Korean encoding, marking every copy), a scan of a real folder, site build, the page in a browser.
**Not checked:** Mac; OneDrive; `move` on real files.

## Every tool page in Korean, and all downloads up to date — 2026-12-31

**Tool(s) used:** Claude Code (Opus 5.6) in VS Code, headless Chrome.

- Asked: the tools here and in the private repo must be the same latest copies, and every page must have English and Korean.
- Done: Korean text for all 35 tool and template pages (steps, needs, limits, results, run figures, picture descriptions and the whole page text). Until now only the title and summary were in Korean. Both languages live in one file; see *Tool pages in two languages* in `SITE-DESIGN.md`. New `scripts/check_languages.py` finds pages where they differ.
- Done: all tools exported again. `attendance_compare.py` (`overrides`) and `final_sheet.py` (colours for the absence count, stale automatic notes no longer return on a rebuild) were behind; both are described on their pages.
- Fixed on the way: links inside the page text of three tools did not work (`~/tools/…`); a row had fallen out of the settings table of the attendance check; the clean-up page said the plan file is next to the term folder, but it is in the private folder.
- Checked: site build; every tool page for broken links, repeated IDs and equal structure; two pages in both languages in a browser; the exported attendance check and final sheet on the made-up class.

**Not checked:** nobody has proofread the Korean yet. The AI wrote it.

## Publish one by one, three levels, new home page — 2026-12-31 (night)

**Tool(s) used:** Claude Code (Opus 5.6) in VS Code, headless Chrome.

- Asked: hide every tool and template until I have tried it in a class; a Start here page with everything in term order; templates that look different from tools; *Coming soon* lists; guides in a menu; a home page that fits the site's purpose; something about A+ grades; a sidebar; my teaching methods; easy material for teachers with no technical experience.
- Done: `visible`, `level` and one `order` scale for all tools; only the three home-page tools are visible. New pages: First steps, Start here, Methods, Make a tool without code (the old Building page is now the advanced one). Six new tool pages, all hidden: Teacher's Assistant, SnapTest, live class check, quiz builder, inbox cleaner, consent forms and letters. The forklift and the two studies moved to the students page.
- Fixed on the way: the Status filter in the Archive had been an empty button.
- Checked: public and preview builds, every internal link and anchor, pages in Chrome in both languages, one at phone width, the group maker with two absent pupils.

**Not checked:** the Korean (written by the AI); the prompts on the two easy pages, which nobody has run yet; screen readers. The Methods page was written from notes, so Aaron has to confirm it describes what he does.

## Report a mistake box - 2027-01-01

- Asked: a link to GitHub Issues so students reading the Korean can report translation errors or other problems, in a different style from the yellow links.
- Done: grey dashed box with two buttons, last in the sidebar or above the footer (`_includes/report.html`). It opens an issue form with the page, title and any selected sentence filled in (`.github/ISSUE_TEMPLATE/`). Labels: `translation`, `bug`.
- **Not checked:** submitting a real report from a student account.
