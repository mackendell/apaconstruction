# APA Construction website

The website for https://apaconstruction.com.my. Plain HTML, CSS and JavaScript: no WordPress, no database.

## Build and preview

```sh
python3 build.py                     # builds the site into dist/
python3 -m http.server -d dist 8000  # open http://localhost:8000
```

## Going live

Push to `main`. GitHub Actions then:

1. updates the preview at https://mackendell.github.io/apaconstruction/ (hidden from Google), and
2. uploads the real site to Hostinger, live in about a minute.

To upload by hand from a Mac with the SSH key set up: `tools/deploy_hostinger.sh`.

## Where to edit

| What | Where |
|---|---|
| Projects, services, contact details, FAQs | `src/content.py` |
| Articles | `src/articles/*.md`, or in the browser with Pages CMS (below) |
| Page layout and text | `src/site/pages/*/index.html` |
| Styles and scripts | `src/static/apa-modern.css`, `src/static/apa.js` |
| Project photos | `src/static/img/projects/<project>/` |
| Home page photo strips | `src/static/img/stock/hero-01..20.webp` |

Design rules are in `DESIGN.md`.

After adding a project or article, run `python3 tools/make_og.py` to make the picture that shows when the
page is shared on WhatsApp or Facebook.

## Writing articles in the browser (Pages CMS)

1. Go to https://app.pagescms.org and sign in with GitHub.
2. Open this repository, then **Articles**.
3. Write the article with **Draft** on. Turn **Draft** off and Save to publish it.

## Backup of the old WordPress site

Taken on 24 Dec 2026, before the switch: on the Mac in `~/apa-backups/hostinger-wordpress-2026-12-24/`,
and on the server in `~/apaconstruction-wordpress-backup-20261224/`.

## Photos

Project, service and team photos are APA Construction's own. The Roofing page slider uses free Unsplash
photos (see `src/static/img/roofing/CREDITS.md`).
