# APA Construction website

The website for https://apaconstruction.com.my. Plain HTML, CSS and JavaScript, with no database.

## Build and preview

```sh
python3 build.py                     # builds the site into dist/
python3 -m http.server -d dist 8000  # open http://localhost:8000
```

## Going live

Push to `main`. GitHub Actions then:

1. updates the preview at https://mackendell.github.io/apaconstruction/ (hidden from Google), and
2. uploads the real site to Hostinger, live in about a minute.

If Hostinger refuses the upload, a check every 30 minutes tries again until the live site matches the
latest commit (`/version.txt` on the live site shows which commit is live).

## Where to edit

| What | Where |
|---|---|
| Projects | `src/projects/*.json`, or in the browser with Pages CMS (below) |
| Services, contact details, FAQs | `src/content.py` |
| Articles | `src/articles/*.md`, or in the browser with Pages CMS (below) |
| Page layout and text | `src/site/pages/*/index.html` |
| Styles | `src/static/apa-modern.css` (design), `src/static/css/legacy.css` (base layout). The build joins them into one `site.css` |
| Scripts | `src/static/apa.js` (one small file, no libraries) |
| Project photos | `src/static/img/projects/<project>/` |
| Home page photo strips | `src/static/img/stock/hero-01..20.webp` |

The design rules are in `DESIGN.md`.

## Editing in the browser (Pages CMS)

1. Go to https://app.pagescms.org and sign in with GitHub.
2. Open this repository, then **Articles** or **Projects**.
3. Work with **Draft** on. Drafts show only on the preview site. Turn **Draft** off and Save to publish.

Photos can be any size or shape: the build resizes them and every photo box crops to a fixed shape.
A broken or missing photo is skipped, not fatal.

## Photos

All photos are APA Construction's own job photos.
