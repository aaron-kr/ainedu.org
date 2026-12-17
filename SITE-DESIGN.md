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
| `/tools/` | Shared tools by group, the made-up class, good tools by others |
| `/tools/<name>/` | One page per tool: screenshot, use, marks, settings, limits, how to run |
| `/archive/` | Every tool, including the four not shared: picture, title, one line |
| `/best-practices/` | Which Korean and US document applies to whom, Korea's five principles |
| `/best-practices/teachers/` | Three course rules with copyable syllabus statements, assignments, exams, misuse, privacy, AI in grading, checklist |
| `/best-practices/students/` | Five steps, AI-use note to copy, what counts as misconduct, three interview questions from your slides, checklist |

Navigation: Tools, Archive, For teachers, For students, Guidelines, Courses ↗. The footer links pailab.io and aaron.kr.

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
| US federal guidance | Taken from news reports, because ed.gov blocks automated reading | Open the letter yourself and check the wording |

The university guideline was read in full, and page numbers on the teacher and student pages refer to its printed pages.

## One point to raise with your universities

The university guideline, published in August 2026, says teachers should not enter student submissions into AI tools (p. 13), and gives no exception for de-identified work. The two AI graders from 2026-1 would not fit it. The site tells teachers to ask their university first, and does not publish those graders.

## Before the repo goes public

1. Read the pages in both languages. The Korean was written by Claude and needs your eye, especially the syllabus statements.
2. Choose licences. Suggestion: MIT for code, CC BY 4.0 for text.
3. Make the repo public, then in Settings → Pages choose "Deploy from a branch", `main`, `/ (root)`. GitHub builds it on every push.
4. For the domain: buy or point `ainedu.org` to GitHub (four A records and a `www` CNAME, as in GitHub's guide), add a `CNAME` file containing `ainedu.org`, uncomment `url` in `_config.yml`, and tick "Enforce HTTPS". Until then the site is at `https://aaron-kr.github.io/ainedu.org/`.
5. Have one colleague try a tool with the made-up class.

## Ideas for later

- **Executed-cell counter** for notebooks. The most wanted tool from the audit, and a good first new page.
- **Korean tool pages.** The tool details are in English, with Korean titles and summaries.
- **"Mistakes we made"** as its own page, from the audit without class details.
- **GNUE January sessions** as a short course for teachers.
- **Rubrics** from `ainedu-tools/rubrics` as copyable pages, once course names are removed.
