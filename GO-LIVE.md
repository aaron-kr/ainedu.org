# Going live

How to put ainedu.org on the web with GitHub Pages, in order. After this, every
push to `main` rebuilds the site in a minute or two.

Repository: `aaron-kr/ainedu.org` (private until step 3).

## 1. Decisions only you can make

- [ ] **Proofread the Korean.** It was written alongside the English; a native
      reader should check the tone and the terms (특히 best-practices 페이지).
- [ ] **Licences** are in place: MIT for code (`LICENSE`), CC BY 4.0 for text
      and pictures (`LICENSE-CONTENT.md`). Change them now if you want
      something else; it is awkward once people have copied the pages.
- [ ] **The forklift image** (`assets/img/forklift*.webp`, `og.jpg`) was made with
      Gemini. `LICENSE-CONTENT.md` puts it under CC BY 4.0 with the rest. If
      you would rather not license it, add it to the "Not covered" list.
- [ ] **The four tools marked "Not shared"** stay listed with their reasons.
      Remove their pages if you would rather not mention them at all.

## 2. Final privacy check

Run these from the repository folder. Each should print nothing.

```bash
git grep -nIiE "jekkilekki|aaronkr\.|@gmail|Users[/\\]jekki" -- . ':!GO-LIVE.md'
git grep -nIE "(19|20)[0-9]{6,8}" -- downloads/ _tools/ | grep -v 2099
git grep -nIiE "JBNU|CBNU|KNUT|WKU|JNUE|Kongju|전북대|충북대|교통대|원광대|공주대" -- . ':!GO-LIVE.md'
git log --all --format="%an <%ae>" | sort -u     # authors in history
```

**Known issue (2026-12-17):** the commits so far have your personal Gmail
address as the author. Making the repository public publishes it. Before step 3:

```bash
# future commits from this folder use GitHub's private no-reply address
git config user.email "<your-id>+aaron-kr@users.noreply.github.com"   # from github.com/settings/emails
# rewrite the existing commits to that address (safe now: private, nobody else has cloned it)
git rebase -r --root --exec "git commit --amend --no-edit --reset-author"
git push --force-with-lease
```

History is easy to rewrite now and impossible to take back after.

## 3. Make the repository public

GitHub Pages on a free account serves only public repositories.

```bash
gh repo edit aaron-kr/ainedu.org --visibility public --accept-visibility-change-consequences
```

(or Settings → General → Danger Zone → Change visibility)

## 4. Turn on Pages

Settings → Pages → Build and deployment → Source: **Deploy from a branch** →
Branch: **main**, folder **/ (root)** → Save. Or:

```bash
gh api -X POST repos/aaron-kr/ainedu.org/pages -f "source[branch]=main" -f "source[path]=/"
```

The first build takes a few minutes. Watch it under the repository's
**Actions** tab ("pages build and deployment").

**Preview before the domain works:** the site is first served at
`https://aaron-kr.github.io/ainedu.org/`. Because that is a sub-folder, set
`baseurl: "/ainedu.org"` in `_config.yml` for the preview, and set it back to
`""` in step 5. Every link in the site goes through `relative_url`, so nothing
else needs to change.

## 5. The ainedu.org domain

The domain is registered at Dreamhost. Dreamhost only needs to hand out DNS
records; GitHub does the hosting.

0. **Dreamhost:** in the panel, open Websites → Manage Websites for
   `ainedu.org`. If it has Dreamhost hosting attached, change it to **DNS only**
   (otherwise Dreamhost keeps its own A records and they clash with GitHub's).
   Then add the records below under **DNS → Manage DNS → Add Record** (Dreamhost
   calls the root name `@` "leave blank").

1. **Verify the domain with GitHub first** (prevents someone else's repository
   claiming it): your GitHub profile → Settings → Pages → Add a domain. GitHub
   gives you a TXT record to add at your DNS provider.
2. At your DNS provider, add:

   | Type | Name | Value |
   |---|---|---|
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | AAAA | @ | 2606:50c0:8000::153 |
   | AAAA | @ | 2606:50c0:8001::153 |
   | AAAA | @ | 2606:50c0:8002::153 |
   | AAAA | @ | 2606:50c0:8003::153 |
   | CNAME | www | aaron-kr.github.io |

   Check these against GitHub's page "Managing a custom domain for your GitHub
   Pages site" on the day: they have not changed in years, but it is their list.
3. Repository → Settings → Pages → Custom domain: `ainedu.org` → Save. This
   commits a `CNAME` file to the repository; pull it afterwards.
4. When the certificate is ready (minutes to a day), tick **Enforce HTTPS**.
5. In `_config.yml`: `url: "https://ainedu.org"` and `baseurl: ""`. Push.
   Do steps 3 and 5 together: between them, links on the site point at
   `/ainedu.org/…` on the new domain and break. After this, the old
   `aaron-kr.github.io/ainedu.org/` address redirects to `ainedu.org` by itself.
   `_config.local.yml` can then be deleted.

## 6. Check the live site

- [ ] Home, Tools (filters work), Archive, one tool page, all four best-practice pages
- [ ] Language switch and dark mode on a phone
- [ ] A download link works (`/downloads/attendance_compare.py`)
- [ ] `https://ainedu.org/sitemap.xml` lists the pages
- [ ] Sharing the link in a chat shows the forklift picture (`og.jpg`)
- [ ] The footer's MIT link opens (it 404s while the repo is private)

## 7. From then on

- Edit, commit, push: Pages rebuilds on its own.
- New or changed tools: work in `ainedu-tools` (private), then
  `python scripts/export_public.py ../ainedu.org` copies the shareable ones
  here and refuses anything with private names, paths or course codes.
- Screenshots: `scripts/make_shots.py` and `scripts/shot_attendance.py`, from
  runs on the made-up class (see their headers).
- Add an entry to `AI_LOG.md` for each piece of AI-assisted work.
