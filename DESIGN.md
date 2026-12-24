# Design guide

The styles live in `src/static/apa-modern.css`. Use the variables at the top of that file.

## Colours

| Use | Colour | Variable |
|---|---|---|
| Headings, footer, button text | `#20262e` | `--apa-ink` |
| Body text | `#4a5059` | `--apa-text` |
| Small grey text | `#545a63` | `--apa-muted` |
| Buttons, thin lines, stars (fill only, never text) | `#fbb03b` | `--apa-amber` |
| Labels, highlighted words, numbers, focus rings | `#a35900` | `--apa-accent` |
| Page backgrounds | `#ffffff`, `#f8f9fa`, `#f0f1f2` | |
| Lines and borders | `#e3e6ea` | `--apa-line` |

`#a35900` is the only coloured text. Don't make it brighter: it would be hard to read on grey.
The logo keeps its own gold. Don't copy it into the UI.

## Font

Poppins for everything.

## Buttons and links

- **Main button:** amber fill, ink text, 8px corners, at least 44px tall. Use it for "Request a site survey".
  One per section at most.
- **Other actions** ("View project", "See all projects"): a text link in ink with a 2px underline.
  On a computer the underline is ink, and amber fills it from left to right on hover.
  On phones the underline is amber.
- No outline buttons, no shadows on buttons, no arrows in buttons.

## Toggles and filters

A white pill. The selected item is filled ink with white text.

## Cards and panels

White, 12px corners, a hairline border (`--apa-ring`) and a soft shadow (`--apa-elev`).

## Section labels

A small house-roof icon before every section label.

## Motion

Only the home page photo strips move. They pause on hover, on tap and on keyboard focus,
and they stay still if the visitor has turned off motion. Nothing else autoplays.

## Photos

- Use APA's own job photos.
- If a stock photo is ever needed, it must look Malaysian: local houses and local workers.

## Words

- The main button always says "Request a site survey".
- Write plainly. No em dashes, buzzwords or made-up numbers.
- Customer reviews are real. Don't edit them.
