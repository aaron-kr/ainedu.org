# ainedu.org

Free tools and plain guidance for teachers and students who want AI to support learning, not replace it.

A Jekyll site for GitHub Pages: a push to `main` rebuilds it.

- [SITE-DESIGN.md](SITE-DESIGN.md): structure, categories, look, sources, what to decide next
- [IMAGES.md](IMAGES.md): prompts and file names for the pictures
- [GO-LIVE.md](GO-LIVE.md): putting it on the web, step by step
- [AI_LOG.md](AI_LOG.md): every AI-assisted change, and what the AI got wrong
- Licences: code [MIT](LICENSE), text and pictures [CC BY 4.0](LICENSE-CONTENT.md)

## Run it locally

```
bundle install
bundle exec jekyll serve --config _config.yml,_config.local.yml
```

Then open http://localhost:4000. (Plain `bundle exec jekyll serve` also works but
serves at http://localhost:4000/ainedu.org/, the same sub-folder as the GitHub
preview address. `_config.local.yml` only changes that for your computer.)

## Add or change a tool

1. Change the tool in the private `ainedu-tools` repo.
2. Run `python scripts/export_public.py ../ainedu.org` there. It refuses to copy anything that still holds private details.
3. Add or edit its page in `_tools/`. The front matter holds the title, summary (English and Korean), `visible` (false until it has been tried in a class), `level` (1–3), `group` (a category id from `_data/groups.yml`), `order` (its place in the whole term, in tens), `when` (tags from `_data/when.yml`), status, screenshot and limits. Write the same in Korean in the `ko:` block and after `<!-- ko -->` (see *Tool pages in two languages* in `SITE-DESIGN.md`), then run `python scripts/check_languages.py`.
4. Make its screenshot from a run on the made-up class (`scripts/make_shots.py`, `scripts/shot_attendance.py`, `scripts/shot_archive.py`, `scripts/shot_excuses.py`).
5. Add an entry to `AI_LOG.md`.

Every name, number and score on this site and in `downloads/` is made up.
