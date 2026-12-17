# ainedu.org

Free tools and plain guidance for teachers and students who want AI to support learning, not replace it.

A Jekyll site for GitHub Pages: a push to `main` rebuilds it. See [SITE-DESIGN.md](SITE-DESIGN.md) for the structure, the look and what to decide next.

## Run it locally

```
bundle install
bundle exec jekyll serve
```

Then open http://localhost:4000.

## Add or change a tool

1. Change the tool in the private `ainedu-tools` repo.
2. Run `python scripts/export_public.py ../ainedu.org` there. It refuses to copy anything that still holds private details.
3. Add or edit its page in `_tools/`. The front matter holds the title, summary (English and Korean), group, status, screenshot and limits.

Every name, number and score on this site and in `downloads/` is made up.
