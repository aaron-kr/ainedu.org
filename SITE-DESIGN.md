# ainedu.org: site design and decisions

December 2026. The reasons behind the site, and what to decide next.

## Two repos

| Repo | Visibility | Holds |
|---|---|---|
| `ainedu-tools` | Private, always | Every tool as collected, the audit, grading notes, AI graders with answer keys, `export_public.py` |
| `ainedu.org` (this one) | Public once you approve it | The website, and only the tool copies that `export_public.py` lets through |

`ainedu-tools` cannot become the site. It holds exam answer keys, course names and real class figures, and a free GitHub organization only serves Pages from public repos.

**To share a tool or an update to one:** change it in `ainedu-tools`, run `python scripts/export_public.py ../ainedu.org`, and commit both. The export copies only the tools listed in `PUBLIC`, replaces each notebook's first cell with a public header, removes outputs, and **stops** if it finds a course code, a university, your username, or a private path.

## Pages

| Page | Purpose |
|---|---|
| `/` | Hero with the forklift image, evidence from the two studies, routes for teachers and students, three featured tools, how we use AI, links to courses.aaron.kr and pailab.io |
| `/tools/` | Shared tools in seven categories, in term order, with filters; the made-up class; good tools by others |
| `/tools/<name>/` | One page per tool: screenshot, use, marks, settings, limits, how to run |
| `/archive/` | Every tool, including the four not shared: picture, title, one line; filters by category, time and status |
| `/best-practices/` | Which Korean and US document applies to whom, Korea's five principles |
| `/best-practices/teachers/` | "Teaching and grading": three course rules with copyable syllabus statements, assignments, exams, misuse, privacy, grading step by step (attendance first) and AI in grading, checklist |
| `/best-practices/building/` | "Building tools with AI": the AI log (template to copy), a made-up class, security/privacy, accessibility and code quality check lists, before sharing |
| `/best-practices/students/` | Five steps, deeper learning vs cognitive offloading, what to try before asking AI, five prompts to copy, AI-use note, misconduct, interview questions, checklist |

Navigation: Tools, Archive, For teachers, For students, Guidelines, Courses ↗. The two teacher pages share a tab switch. The footer links pailab.io and aaron.kr and states the licences.

## Categories and order

`_data/groups.yml` lists seven categories in the order a term uses them; each tool's front matter has `group`, `order` (its place in the term) and `when` (tags from `_data/when.yml`: every class, weekly, midterm, final, end of term, any time).

| # | Category | When | Tools |
|---|---|---|---|
| 1 | Attendance | From week 1 | QR check-in app, QR attendance table, attendance check |
| 2 | Google Classroom | Weekly | Classroom collector |
| 3 | GitHub repos | Weekly | file scanner, file counter, classroom grader, source files per assignment, README links, directory tree |
| 4 | Homework grading | After each deadline | Python run checker, PHP grader, Entry checker (held) |
| 5 | Tests and exams | Midterm, final | SnapScore demo, the two AI graders (held) |
| 6 | Feedback | End of term | peer feedback app, team repo statistics |
| 7 | Privacy | Any time | de-identification lab |

Filters are plain buttons (`aria-pressed`) and work from a link: `/tools/?group=attendance`, `/tools/?when=weekly`, `/archive/?status=held`. Without JavaScript every card shows.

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

The forklift yellow is too light for text on white (about 2:1), so links use the darker amber, which passes WCAG AA.

**Type:** Space Grotesk for headings (also used on kspai.org and in your slides), Inter for text, Noto Sans KR for Korean, JetBrains Mono for code.

**Shared with your other sites:** the EN/한국어 and light/dark buttons work the same way as on courses.aaron.kr and kspai.org, and the choice is remembered. The first visit follows the browser's language and theme.

## Screenshots

Every tool picture is real output: `downloads/make_demo_data.py` builds a made-up class, each public notebook runs on it, and the printed result is drawn in a window frame. Four tools that cannot run that way (the Google collector, the Entry checker and the two AI graders) show an illustration with made-up data, and their captions say so. The three web apps show their live pages.

To redo them after a tool changes: run `make_demo_data.py`, run each notebook with `scripts/run_tool.py`, then draw the pictures with `scripts/make_shots.py`. The instructions are at the top of each script.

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
| US federal guidance | Taken from news reports, because ed.gov blocks automated reading | Download the documents below and check the wording |

The university guideline was read in full, and page numbers on the teacher and student pages refer to its printed pages.

## US documents to download yourself

ed.gov refused automated reading (HTTP 403), so the US row on the Guidelines page rests on news reports. These are the documents to open and save. Titles and dates are as reported; where a document may have moved, search its exact title on ed.gov or federalregister.gov.

| Document | Date | Where | Why |
|---|---|---|---|
| Dear Colleague Letter on using federal grant funds for AI in education | 22 Jul 2025 | ed.gov, linked from the press release on the Guidelines page | The five conditions we quote (educator-led, ethical, accessible, transparent, data-protecting) |
| Proposed supplemental priority on advancing AI in education | Jul 2025 | Federal Register, published with the letter | What was proposed and the comments asked for |
| Final priority on AI (Federal Register document 2026-07087) | effective 13 May 2026 | federalregister.gov, search "2026-07087" | The binding version for discretionary grants |
| Executive Order 14277, "Advancing Artificial Intelligence Education for American Youth" | 23 Apr 2025 | federalregister.gov or whitehouse.gov | Background for both of the above |
| *Artificial Intelligence and the Future of Teaching and Learning* (Office of Educational Technology) | May 2023 | ed.gov; the office closed in 2025, so it may only be in an archive | Older but still the most cited US report on AI in teaching |
| *Empowering Education Leaders: A Toolkit for Safe, Ethical, and Equitable AI Integration* | Oct 2024 | as above | A policy toolkit for schools |

Once you have them, check the wording of the US row and the "How we read these" paragraph, which says we could not open the originals.

## One point to raise with your universities

The university guideline, published in August 2026, says teachers should not enter student submissions into AI tools (p. 13), and gives no exception for de-identified work. The two AI graders from 2026-1 would not fit it. The site tells teachers to ask their university first, and does not publish those graders.

## Going live

The steps (privacy checks, making the repo public, Pages, the domain, what to check) are in [GO-LIVE.md](GO-LIVE.md). One thing to settle first: the existing commits carry your personal email as author.

## Licences

Code under MIT (`LICENSE`), text and pictures under CC BY 4.0 (`LICENSE-CONTENT.md`), stated in the footer. Teachers can copy the syllabus statements and checklists into their own courses with credit.

## AI log

`AI_LOG.md` records every AI-assisted change, in the same form as the snapscore repo's log; the Building page recommends the same to readers. `ainedu-tools` has its own log for private details.

## Ideas for later

- **More attendance layouts.** The attendance check reads five export layouts; a sixth school needs a small reader. A generic "one column per date" reader would cover most.
- **Google Drive.** The claude.ai Drive and Sheets connectors can read and write sheets by file ID, but then the AI sees student names. For student data keep to: download, run the script locally (or in Colab with Drive mounted), re-upload.
- **Executed-cell counter** for notebooks. The most wanted tool from the audit, and a good first new page.
- **Korean tool pages.** The tool details are in English, with Korean titles and summaries.
- **"Mistakes we made"** as its own page, from the audit without class details.
- **GNUE January sessions** as a short course for teachers.
- **Rubrics** from `ainedu-tools/rubrics` as copyable pages, once course names are removed.
