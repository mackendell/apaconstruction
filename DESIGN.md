# DESIGN.md: APA Construction website

Direction for any UI work on this site. `src/static/apa-modern.css` applies it on top of the
base layout styles. Check changes against the antislop rules
(https://github.com/miqdadbadjuber/anti-slop).

## Design read

Reading this as: a local construction and renovation contractor site for homeowners in Taiping,
Perak and Penang, in a calm, photo-led, practical style.
Dial: ENERGY 1 / RHYTHM 2 / MOTION 1 (chosen by the owner on 2026-12-21: "Solid & calm").

## Identity (kept from the existing brand)

| Decision | Reason (one line) |
|---|---|
| Typeface: Poppins (headings and body) | Already APA's site font; its round geometric shapes echo the logo lettering. |
| Ink `#20262e` (headings, footer) | The existing brand dark; high contrast on white for older readers. |
| Body text `#4a5059` / `#545a63` | The old `#757980` failed WCAG AA (4.15:1); these pass at 6.6 to 8.1:1. |
| Accent: amber `#fbb03b` for solid buttons only | One accent for the one action that matters (asking for a site survey). |
| Accent text: ONE warm gold `#a35900` (`--apa-accent`) | Owner saw "dark gold and orange" mixed (2026-12-21). One shade covers labels, links, highlighted words, numbers and focus rings. Owner picked this brighter gold on 2026-12-22 (was `#8a5a0b`). 5.3:1 on white, 4.7:1 on the darkest grey background; do not go brighter, it would fail 4.5:1. |
| Button text: ink on amber, not white | White on amber was 1.85:1; ink on amber is 8.25:1. |

### Design system (stick to it)

| Thing | Rule |
|---|---|
| Colours | Ink `#20262e` for headings. Amber `#fbb03b` only as a fill: main buttons, thin rules, star icons. Warm gold `#a35900` is the only coloured text. No other accent. |
| Main button | Amber fill, ink text, 8px radius, 44px tall. One per section at most: "Request a site survey". |
| Secondary action | A text link: ink text with a 2px ink underline; on hover or focus, amber fills the underline from left to right (owner's request, 2026-12-22). On phones and touch screens there is no hover, so the underline is amber from the start (owner, 2026-12-23). 44px tap height. No fill, outline or shadow, because shadows mean "panel" here. "View Project", "View Profile", "View All Projects". Owner picked this on 2026-12-21 after trying grey, then white with a shadow. |
| Outline buttons | Not used. Removed 2026-12-21. |
| Toggles | Two options in one white pill; current page filled ink with white text (Case Studies / Gallery). |
| Contact | One WhatsApp form (name, phone, site address, message) inside the "Next steps" box on every page; no popup. Every survey button scrolls to it. It only builds a WhatsApp message: there is no server and nothing is stored. |
| Text links | Dark amber, underlined. |
| Surfaces | White cards with `--apa-ring` plus `--apa-elev`; page greys `#f8f9fa`, `#f0f1f2`. |

The logo keeps its own gold gradient: it is artwork, not a UI colour.

Palette: ink + one amber (fill) + one dark amber (text). Neutrals are the original cool greys: white, `#f8f9fa`, `#f0f1f2`, lines `#e3e6ea` (owner asked to drop the warm beiges, 2026-12-21).

## Identity motif

A small house-roof mark (roof, eaves, chimney) before every section label. It replaced a plain chevron that read as an expand/collapse arrow.
Reason: roofing is APA's specialty, and it marks the site as theirs.

## Layout and components

| Decision | Reason |
|---|---|
| Hero: two photo strips laid like brickwork (same-size photos, second row offset by half a photo) | Echoes the building trade (a brick bond) and keeps the strips tidy while showing many kinds of work. |
| Hero strips move slowly; they pause on hover, keyboard focus, or a tap (touch); still under reduced motion | The one moving element on the site (MOTION 1). Owner asked for no visible pause button (2026-12-21), so pausing is built into the strips themselves to still meet R-39. |
| Carousels: no autoplay | Calm dial; people read testimonials and slides at their own pace. |
| Testimonial cards: equal height, text left, small round photo + name at the bottom | Reading order is quote then person; equal heights stop names jumping around. |
| Elevation: one style, a hairline outline plus a soft, wide, pale shadow (no dark drop shadows) | Owner preferred this softer look; it marks things that sit above the page (floating header, cards, menus) without looking heavy. |
| No arrows on buttons | The button label already says what happens. |
| Dot-pattern decorations removed | Decoration with no meaning (R-07). |
| "How it works" kept at 3 steps, shown as plain numbers | It is APA's real process (enquiry, reply, schedule); the round-badge template look is gone. |
| Radius: 8px buttons, 12px cards (14px floating header) | Few sizes, so the hierarchy reads clearly. |
| Header: 72px at rest; after scrolling it shrinks to 58px and floats as a rounded bar | Keeps navigation and the survey button in reach while giving the page more room. |

## Copy

- Main call to action: "Request a site survey". The company quotes only after a site survey, so the button says the real next step.
- No em dashes, no buzzwords, no invented numbers. Testimonials are real customer reviews.

## Service pages (construction, roofing, iron work, flooring, furniture)

Built by `build.py` (`service_main`) from `src/content.py`, inside the shared header and footer.
Order: intro + main photo, overview with a sticky "What you need to know" note, what's included,
photos of APA's own jobs (a grid instead of a slider that hid 4 of 5 photos), related projects,
how it works, why APA, three short real reviews, links to the other services.
Reason: one clear path from "what is this" to "show me" to "how do I start", with sections that
differ in shape (split, grid, list, row) instead of the same block repeated.

