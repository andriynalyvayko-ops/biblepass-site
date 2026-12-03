# biblepass.app

The public website of the BiblePass iPhone app: home page, landing pages, blog with free Bible reading plans, privacy policy and terms. Built the same way as ilovemyparents.app.

## How it is published

Every change on `main` is built and published by GitHub Actions (`.github/workflows/deploy.yml`) in a minute or two. The same workflow also runs every morning at 05:17 UTC, so an article or page dated today goes live on its own. If a build fails, the site stays as it was and GitHub emails the owner.

## Admin panel

https://biblepass.app/admin/ : sign in with "Sign In Using Access Token", a GitHub fine-grained token with access to this repository only and the permission **Contents: Read and write**.

- **Статті**: blog articles (`/blog/<slug>/`).
- **Сторінки**: landing pages at the site root (`/<slug>/`).
- **Налаштування**: App Store link (empty: buttons say "Coming soon" and lead to `/get/`), Google Analytics id, author.

## What is where

| Folder | What |
| --- | --- |
| `content/articles/` | one `.md` file per blog article; the file name is the address |
| `content/pages/` | one `.md` file per landing page at the root |
| `content/settings.json` | App Store link, analytics id, author |
| `content/privacy.html`, `content/terms.html` | privacy policy and terms of use |
| `content/includes/` | plan tables an article pulls in with `{{include file="name"}}` |
| `templates/` | the design: header, footer, cards, home page, special blocks |
| `static/` | files served as they are: app screenshots, social images, PDF plans, `/admin` |
| `build.mjs` | builds everything into `_site/` |
| `plan.py`, `scripts/` | Python tools that make the PDF plans, plan tables and social images |

A file whose `date` is after today stays off the site until that morning.

## Writing

Ordinary Markdown, plus: checklists (`- [ ] `), a note in a cream box (a line starting with `> `), and blocks on a line of their own:

- `{{app screen="reading" alt="…" label="In the app" title="…" text="…"}}` (screens: `home`, `reading`, `earned`, `books`, `pick-apps`)
- `{{download file="/downloads/x.pdf" label="Free download" title="…" text="…" button="…"}}`
- `{{include file="name"}}`

Inside these lines write a double quote as `&quot;`.

## Building on a computer

```
npm ci
npm run build
```

To remake the PDF plans and plan tables: `pip install reportlab` and `python3 scripts/make_plans.py`. Social images: `python3 scripts/make_og.py`.
