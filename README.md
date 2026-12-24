# APA Construction website (static)

Static website for https://apaconstruction.com.my: plain HTML, CSS and JavaScript with no database or
server code. Every style, font, script and image is stored in this repo, so it doesn't depend on any
outside service.

## How it works

1. `src/site/` holds the page templates (`pages/`) and their CSS, JS, fonts and images (`files/`).
   The templates are edited by hand.
2. `build.py` turns `src/site/` into the finished site in `dist/`:
   - removes leftover internals from the templates
   - swaps the home hero strips for the 20 photos in `src/static/img/stock/`
   - makes the contact form send to WhatsApp (`src/static/apa.js`)
   - adds titles, descriptions, schema.org data, `llms.txt`, Markdown copies, sitemap and robots.txt
   - builds articles from `src/articles/*.md` in the same look as the other pages

```sh
python3 build.py                     # writes ./dist
python3 -m http.server -d dist 8000  # open http://localhost:8000
```

Push to `main` and GitHub Actions rebuilds and publishes the site.

## Design

`DESIGN.md` holds the design direction (calm, photo-led; dials ENERGY 1 / RHYTHM 2 / MOTION 1) and the
reason for every choice. `src/static/apa-modern.css` applies it on top of the base layout styles, and
`src/static/apa.js` runs the hero pause button, carousel button labels and the WhatsApp form.
Check UI changes against https://github.com/miqdadbadjuber/anti-slop.

## Edit things

| What | Where |
|---|---|
| Hero strip photos | `src/static/img/stock/hero-01..20.webp` (01-10 top strip, 11-20 bottom strip) |
| Roofing System page slider | `src/static/img/roofing/slide-1..5.webp` |
| Photos that override template images (home founder photo, company/contact roof photo) | `src/static/assets/media/` |
| Articles | `src/articles/*.md` |
| Facts for AI (llms.txt, Markdown pages, schema) | `src/content.py` |
| Page text and layout | `src/site/pages/*/index.html` (the page templates) |

## Writing articles with AI

Use the prompt in `docs/ARTICLE-PROMPT.md`.

## AI-friendly features

- `llms.txt` and `llms-full.txt` at the root: a summary and the whole site as plain text, for AI assistants.
- Every page has a Markdown copy at `<page>/index.md`, linked with `<link rel="alternate" type="text/markdown">`.
- Schema.org JSON-LD on every page: GeneralContractor (address, areas served: Taiping, Kamunting,
  Perak, Penang), Service, FAQPage, Review, BreadcrumbList, BlogPosting.
- `robots.txt` lets AI crawlers in (GPTBot, ClaudeBot, PerplexityBot, Google-Extended and others).

## Link previews (WhatsApp, Facebook)

Each page has its own share picture in `src/static/img/og/`: one of APA's own job photos, the logo and the page title.
After adding a project or article, run `python3 tools/make_og.py` (needs `pip install pillow fonttools brotli`) to make its card.
Without a card, a page falls back to its own photo, then to the home card.

## Preview vs. live

- Preview (GitHub Pages): built with `NOINDEX=1`, so search engines skip it. Canonical links point to
  apaconstruction.com.my.
- Live: every push to `main` also builds the real site and uploads it to Hostinger
  (`domains/apaconstruction.com.my/public_html`) over SSH. Secrets: `HOSTINGER_SSH_KEY`, `HOSTINGER_SSH_TARGET`,
  `HOSTINGER_KNOWN_HOSTS`. `deploy/.htaccess` is copied in. By hand: `tools/deploy_hostinger.sh`.
- WordPress backup (24 Dec 2026): `~/apa-backups/hostinger-wordpress-2026-12-24/` on the Mac and
  `~/apaconstruction-wordpress-backup-20261224/` on the server. Undo the switch by moving that
  `public_html` back.

## Photo credits

Project, service and team photos are APA Construction's own. Hero strip and roofing slider photos come from
Unsplash; see `src/static/img/stock/CREDITS.md` and `src/static/img/roofing/CREDITS.md`.

## Writing articles in the browser (Pages CMS)

1. Go to https://app.pagescms.org and sign in with GitHub (the account that owns this repo).
2. Install the Pages CMS GitHub App when asked, and give it access to this repository.
3. Open the repository. You will see **Articles** (all files in `src/articles/`).
4. **New article**: fill in Title, Short summary, Web address, Date, Keywords, Cover photo and the Article text.
   Leave **Draft** on while writing; every Save is kept but not shown on the site.
5. To publish: turn **Draft** off and Save. GitHub Actions rebuilds the site; it is live in about a minute.

Settings live in `.pages.yml`. Photos you upload go to `src/static/img/articles/` (keep them under 500 KB).
If a publish fails (for example a photo link is wrong), the old site stays up; check the Actions tab on GitHub.
