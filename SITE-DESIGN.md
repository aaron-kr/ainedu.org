# ainedu.org: site design and decisions

December 2026. The reasons behind the site, and what to decide next.

## Two repos

| Repo | Visibility | Holds |
|---|---|---|
| `ainedu-tools` | Private, always | Every tool as collected, the audit, grading notes, AI graders with answer keys, `export_public.py` |
| `ainedu.org` (this one) | Public once you approve it | The website, and only the tool copies that `export_public.py` lets through |

`ainedu-tools` cannot become the site. It holds exam answer keys, course names and real class figures, and a free GitHub organization only serves Pages from public repos.

**To share a tool or an update to one:** change it in `ainedu-tools`, run `python scripts/export_public.py ../ainedu.org`, and commit both. The export copies only the tools listed in `PUBLIC`, replaces each notebook's first cell with a public header, removes outputs, and **stops** if it finds a course code, a university, your username, or a private path.

## Publishing one tool at a time (31 Dec 2026)

Every file in `_tools/` has three fields that decide where and whether it shows:

| Field | Meaning |
|---|---|
| `visible: true / false` | `false` = the public page only says *Coming soon*, and Tools / Templates list its name, short name and description. `true` = full page and card. |
| `order: 10, 20, 30 …` | Its place in the whole term. One scale for all tools, in steps of 10 so that something can go between. Used on every page. |
| `level: 1 / 2 / 3` | Easy, some setup, advanced (`_data/levels.yml`). Shown as dots; there is a filter on each list. |

`/start/` puts a tool under the **first** tag in its `when:` list. Categories come in the order of `_data/groups.yml`.

**To publish a tool:** try it, set `visible: true`, run `python scripts/check_languages.py`, commit and push.
The local preview (`_config.local.yml` has `preview: true`) always shows every page in full, with a note on hidden ones.
`visible: false` hides the page, not the file: this repository is public, so files in `downloads/` can still be opened by
someone who knows the address. Remove a file from `downloads/` if it must really not be available.

## Who the site is for

Teachers. Students get one page (and links to courses.aaron.kr, which is for them). Three kinds of teacher, so three entrances:
new to AI (`/first-steps/`), used it a little (`/best-practices/building/`, no code), comfortable with code (`…/building/advanced/`
and the level 3 tools). The no-code page follows the same path as Part 04 of 『요즘 교사를 위한 AI 디지털 수업 설계 가이드』.

## Pages

| Page | Purpose |
|---|---|
| `/` | What the site is for: AI counts, teachers teach. Who does what, three published tools, entrance by experience, how we use AI, the forklift for students |
| `/first-steps/` | Teachers new to AI: one rule, three prompts, how to check without checking everything, easy tools |
| `/start/` | Every tool and template in term order, built from `order` and `when` |
| `/tools/`, `/templates/` | By category: published ones as cards, the rest as a *Coming soon* list |
| `/tools/<name>/` | One page per tool, always in this order: title, one line, the teal **Example run** strip (when there is one), button, screenshot, the purple **How to use it** box, *Use it when*, *What you get*, reference sections, Settings, *What it cannot tell you* |
| `/tools/running/` | Running a tool: terminal, paths, Python, common errors |
| `/methods/` | How Aaron teaches; text and order in `_data/methods.yml` |
| `/archive/` | Everything. Templates have a purple edge and a badge |
| `/best-practices/` | Which Korean and US document applies to whom |
| `/best-practices/teachers/` | Course rules, assignments, exams, misuse, privacy, grading, keeping the A+ meaningful |
| `/best-practices/students/` | Forklift, the two studies, five steps, what an A+ is worth, prompts |
| `/best-practices/building/` | Make a tool without code, with a working group maker |
| `/best-practices/building/advanced/` | AI log, made-up class, security, accessibility and code quality checks |

The guide pages share a sidebar (`_includes/sidebar.html`): contents built from the headings, one box for that page, the other
guides. Pictures: `IMAGES.md`. Menu: `_data/nav.yml` (an entry with `items` is a dropdown).

## Categories and order

**Run instructions and settings (Dec 2026).** Every `.py` tool page gets a standard *Open a terminal in the folder where you saved the file* step from `_includes/howto.html` (after the page's own "Download …" step; `terminal: false` turns it off). Tools with settings have a **Sample settings** button: one small file per tool in `downloads/config/`, written by `scripts/build_configs.py` from the page's `config:` (notebooks, saved as `config.json` with the `teachers` block) or from the first json block under its settings heading (`settings:` / `settings_name: attendance_classes.json` for the attendance check and final sheet). Rerun the script after changing a `config:`. `config.example.json` (every tool) stays as the optional big file.

`_data/groups.yml` lists seven categories in the order a term uses them; each tool's front matter has `group`, `order` (its place in the term, see above) and `when` (tags from `_data/when.yml`: start of term, every class, weekly, midterm, final, end of term, any time).

| # | Category | When | Tools |
|---|---|---|---|
| 1 | Attendance | From week 1 | attendance and grade sheet (order 0, set up before week 1), week-1 roster form (order 0.5, feeds the sheet's Roster tab), QR check-in app, QR attendance table, attendance check |
| 2 | Google Classroom | Weekly | Classroom collector |
| 3 | GitHub repos | Weekly | file scanner, file counter, classroom grader, source files per assignment, README links, directory tree; team project check, peer activity, discussions check, team repo statistics |
| 4 | Homework grading | After each deadline | Python run checker, PHP grader, Entry checker (held) |
| 5 | Tests and exams | Midterm, final | SnapScore demo, the two AI graders (held) |
| 6 | Feedback | End of term | peer feedback app |
| 7 | Privacy | Any time | de-identification lab |

Filters are plain buttons (`aria-pressed`) and work from a link: `/tools/?group=attendance`, `/tools/?when=weekly`, `/archive/?status=held`. Without JavaScript every card shows.

**Works with (Dec 2026).** Each tool's front matter also has `uses:`: ids from `_data/uses.yml` for the platform or kind of student work it handles (GitHub, Google Classroom, Google Forms, Excel sheet, QR / phones, KakaoTalk, Gmail, Python code, notebooks, PHP, SQL, Entry, paper tests, AI model, term folders). They show as green pills on the cards and next to the download button, and as a third filter row (`/tools/?uses=github`). The category says *when and why* you use a tool; `uses` says *where*. Since Dec 2026 the GitHub repos category also holds the team-project tools (team project check, peer activity: issues and pull requests on other teams, discussions check, team repo statistics).

## Look

From the Gemini slides and image: warm off-white, near-black text, amber accents, sans-serif type.

| Token | Light | Dark |
|---|---|---|
| Background | `#fafaf9` | `#18181b` |
| Hero and bands (the image's own background) | `#f8f8ee` | `#232326` |
| Text | `#3f3f46` | `#d4d4d8` |
| Headings | `#18181b` | `#fafaf9` |
| Accent fill (forklift yellow) | `#f5a804` | `#f5a804` |
| Accent text and links | `#b45309` | `#fbbf24` |
| Second accent, the "How to use it" box (purple, as on courses.aaron.kr) | `#ddd7ff` fill, `#8b5cf6` border, `#5b21b6` heading | `#2b2547` fill, `#a78bfa` border, `#c4b5fd` heading |
| Third accent, the "Example run" figures (teal) | `#0f766e` numbers, `#0d9488` border, 10% fill | `#5eead4` numbers, `#2dd4bf` border |

The forklift yellow is too light for text on white (about 2:1), so links use the darker amber, which passes WCAG AA.

**The How to use it box** (`_includes/howto.html`, added December 2026): a rounded purple box (2px border) right under the screenshot, the same purple as courses.aaron.kr. It also tells the visitor where the run statistics go.

**Example run** (front matter `run_stats:` list of `{ n, label }`, plus `run_note`): a teal strip between the summary and the download button, numbers larger than their labels. Only real runs: the numbers come from `_tool_stats.jsonl` via `ainedu-tools/scripts/stats_report.py`, which suggests a block per tool. A page with no real run yet shows no strip. Its content comes from each page's front matter: `needs` (one line), `howto_first`, `howto`, `howto_out`; a page with `config:` also gets the three standard notebook steps (private folder, `config.json`, Run All) in the middle. Write site links in steps as `](~/tools/…)`. Held tools have no box. Keep running steps out of the page body: they belong in the box.

**Type:** Space Grotesk for headings (also used on kspai.org and in your slides), Inter for text, Noto Sans KR for Korean, JetBrains Mono for code.

**Shared with your other sites:** the EN/한국어 and light/dark buttons work the same way as on courses.aaron.kr and kspai.org, and the choice is remembered. The first visit follows the browser's language and theme.

## Screenshots

A tool page without `shot:` has no picture (the figure is skipped); used for discussions-check and score-tab until a made-up run is drawn.

Every tool picture is real output: `downloads/make_demo_data.py` builds a made-up class, each public notebook runs on it, and the printed result is drawn in a window frame. Four tools that cannot run that way (the Google collector, the Entry checker and the two AI graders) show an illustration with made-up data, and their captions say so. The three web apps show their live pages.

To redo them after a tool changes: run `make_demo_data.py`, run each notebook with `scripts/run_tool.py`, then draw the pictures with `scripts/make_shots.py`. The instructions are at the top of each script.

Script tools have their own picture scripts (`scripts/shot_*.py`), each a real run on made-up data. `shot_final.py` draws the FINAL sheet with the same conditional colours as the workbook (marks red / yellow / blue / purple, changes as coloured bold text, banded total and grade, zebra rows, week lines). `shot_sql.py` needs a local throwaway MariaDB on port 3399 (see the SQL exam grader page): it writes five made-up repos with typical mistakes and grades them with the demo exam in `downloads/demo-shop.*`. `shot_grades.py` draws two: the grade check on 32 made-up students (a CSV run with `--out` so nothing goes to the private folder) and the team project check on four made-up git repos with made-up talk ratings.

## The slides

I did not publish the PPTX. Two of its figures need correcting first:

- **"AI-assisted students scored 48% higher on homework, then 17% worse on closed-book exams."** The study was of practice sessions in one Turkish high school, in maths. Also, a second group with a tutoring-style AI did not lose ground on the exam. The home page states it that way.
- **"19% worse accuracy."** The paper reports 19 percentage points.

The three interview questions on slide 2 are on the students page as questions to answer aloud.

## Facts to keep up to date

| Item | Status on 17 Dec 2026 | Next step |
|---|---|---|
| 교육분야 인공지능 윤리원칙(2026) | Draft from 16 Dec 2026 | Replace the draft wording when the final version is out, before March 2027 |
| 학교 생성형 AI 활용 가이드 | Announced, not yet published | Add it to the guidelines table |
| US federal guidance | Originals read 2026-12-17 (see US sources) | Check for a new letter or priority each term |

The university guideline was read in full, and page numbers on the teacher and student pages refer to its printed pages.

## US sources

Read on 2026-12-17 from PDFs downloaded by hand (ed.gov refuses automated reading), then deleted from the repo: the site links to the originals.

| Document | Read | Used on |
|---|---|---|
| Dear Colleague Letter on AI, 22 Jul 2025 (2 pp.) | in full | Guidelines table; student page quote "learn with – rather than exclusively from – AI" |
| Proposed AI priority, FR 2025-13650, 21 Jul 2025 | in full | Guidelines table |
| Final AI priority, FR 2026-07087, 13 Apr 2026, in force 13 May 2026 | in full | Guidelines table: (a) AI literacy and CS, (b) appropriate and ethical use; privacy left to states and districts; definition of AI literacy |
| Executive Order 14277, 23 Apr 2025 (FR 2025-07368) | in full | Guidelines table |
| NEA comments on the proposed priority, 20 Aug 2025 | in full | Guidelines table ("US teachers' view") |
| *AI and the Future of Teaching and Learning*, May 2023 (71 pp.) | recommendations, assessment chapter | home page and teacher page: electric bike, not robot vacuum (p. 53); grading simpler parts (p. 38) |
| *Empowering Education Leaders* toolkit, Oct 2024 (79 pp.) | privacy, risk and professional learning modules | teacher page: cheating detection as high-risk (pp. 7, 48), FERPA (p. 12); attendance app: no biometric attendance (p. 7) |
| Final priority on career pathways, FR 2026-07084, and its proposal (Sep 2025) | skimmed | not used: about workforce, AI only in passing |

Page numbers on the site are printed page numbers (PDF page minus 4 for the 2023 report, minus 5 for the toolkit).

## One point to raise with your universities

The university guideline, published in August 2026, says teachers should not enter student submissions into AI tools (p. 13), and gives no exception for de-identified work. The two AI graders from 2026-1 would not fit it. The site tells teachers to ask their university first, and does not publish those graders.

## Going live

The steps (privacy checks, making the repo public, Pages, the domain, what to check) are in [GO-LIVE.md](GO-LIVE.md). One thing to settle first: the existing commits carry your personal email as author.

## Licences

Code under MIT (`LICENSE`), text and pictures under CC BY 4.0 (`LICENSE-CONTENT.md`), stated in the footer. Teachers can copy the syllabus statements and checklists into their own courses with credit.

## AI log

`AI_LOG.md` records every AI-assisted change, in the same form as the snapscore repo's log; the Building page recommends the same to readers. `ainedu-tools` has its own log for private details.

## The attendance and grade sheet

`assets/js/attendance-template.js` builds the workbook with ExcelJS, in the browser (the form on the tool page; `assets/vendor/exceljs.min.js` is loaded only when the button is pressed) and in Node (`scripts/build_attendance_template.js` writes the four files in `downloads/`; `.gitignore` lets only `attendance-template-*.xlsx` through). After changing the generator, rebuild the downloads and the screenshot (`scripts/shot_attendance_sheet.js`). Layouts: `weekly` (version 1), `separate`, `none`, and `grouped` (version 2: all class hours, then `hwCount` homework columns, then the exam blocks with Ver / parts / Note / Ttl).

Choices behind it, from five real end-of-term sheets:
- **A "kind" row** (A, H, MID, FIN, N, T, -) instead of unique symbols per purpose. Formulas use `SUMPRODUCT` with exact comparison, which avoids `COUNTIF`'s wildcards (`~ * ?`) and lets homework sit inside each week.
- **Rules in Setup cells,** not numbers typed into formulas (the old sheets had `× 0.385`, `/ 2.25`, `× 1.67`, and excused costs of 0, 0.25 and 0.75 in different classes).
- **`e` for excused** (typeable) with `◆ ♦` still counted; Korean-keyboard slips `ㅌ ㄷ ㅐ` counted as `x e o`; `#` as late.
- **Given score** = total stretched into the grade's band, which matches how the GIVEN columns were filled by hand.
- **Student view** with masked IDs, for sharing through `IMPORTRANGE`; the sheet itself is never shared.
- Tested by computing a hand-made student in HyperFormula and by converting the demo in Google Sheets (formulas, 29 colour rules and freezes all survived).

`sheet_copy` in the tool's front matter maps `2h`, `3h`, `4h` to public, blank Google Sheets copies of the templates in the owner's Drive ("anyone with the link can view"). The page's hour buttons switch the **Make a copy** link (`docs.google.com/spreadsheets/d/<ID>/copy`) and the download. After changing the generator, replace those three sheets' contents too (same file IDs), or the copy button hands out the old version.

## Tool pages in two languages

Each `_tools/*.md` file holds both languages. Change both together.

- Front matter: the English fields, then a `ko:` block with the Korean ones (`needs`, `howto_first`, `howto`, `howto_out`, `limits`, `run_labels`, `run_note`, `link_label`, `shot_alt`). Lists have the **same number of items in the same order** as the English.
- Page text: English first, then `<!-- ko -->` and the Korean. `<!-- en -->` goes back to English and `<!-- all -->` starts a part for both, for things that may appear only once, such as the sheet builder.
- A Korean heading that is linked to needs its own ID: `## 설정 파일 {#ko-settings-file}`.
- `scripts/check_languages.py` reports pages where the two do not match.

## Search and the 404 page

`search.json` is built by Liquid: every tool, every page with a title, and each `<h2 id>` section of those pages (English and Korean). `_includes/search.html` loads it on first use and ranks by how many words match, so a typo in one word does not hide everything. It is on the Tools page and the 404 page; on the 404 page it searches the words of the missing address. The 404 page also has the hero picture and the featured tools.

## Local preview

`bundle exec jekyll serve --config _config.yml,_config.local.yml` serves at `localhost:4000/`, as on the real domain. Plain `jekyll serve` uses the GitHub preview's `/ainedu.org` sub-folder.

## Ideas for later

- **More attendance layouts.** The attendance check reads five export layouts; a sixth school needs a small reader. A generic "one column per date" reader would cover most.
- **Google Drive.** The claude.ai Drive and Sheets connectors can read and write sheets by file ID, but then the AI sees student names. For student data keep to: download, run the script locally (or in Colab with Drive mounted), re-upload.
- **Executed-cell counter** for notebooks. The most wanted tool from the audit, and a good first new page.
- **"Mistakes we made"** as its own page, from the audit without class details.
- **GNUE January sessions** as a short course for teachers.
- **Rubrics** from `ainedu-tools/rubrics` as copyable pages, once course names are removed.
