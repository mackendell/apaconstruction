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

## Where to edit

| What | Where |
|---|---|
| Projects | `src/projects/*.json`, or in the browser with Pages CMS (below) |
| Services, contact details, FAQs | `src/content.py` |
| Articles | `src/articles/*.md`, or in the browser with Pages CMS (below) |
| Page layout and text | `src/site/pages/*/index.html` |
| Styles and scripts | `src/static/apa-modern.css`, `src/static/apa.js` |
| Project photos | `src/static/img/projects/<project>/` |
| Home page photo strips | `src/static/img/stock/hero-01..20.webp` |

The design rules are in `DESIGN.md`.

## Editing in the browser (Pages CMS)

1. Go to https://app.pagescms.org and sign in with GitHub.
2. Open this repository, then **Articles** or **Projects**.
3. Work with **Draft** on. Drafts show only on the preview site. Turn **Draft** off and Save to publish.

The project **Sample Project: Every Block You Can Use** shows every part of a project page. It stays a draft.
Photos can be any size or shape: the build resizes them and every photo box crops to a fixed shape.
A broken or missing photo is skipped, not fatal.

## Backup of the old WordPress site

Taken on 24 Dec 2026, before the switch: on the Mac in `~/apa-backups/hostinger-wordpress-2026-12-24/`,
and on the server in `~/apaconstruction-wordpress-backup-20261224/`.

## Photos

All photos are APA Construction's own job photos.
