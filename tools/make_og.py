"""Make the link-preview pictures (Open Graph cards) shown when a page is shared on WhatsApp, Facebook, etc.

Each card is 1200x630: one of APA's own job photos, the logo, and the page title.
Writes src/static/img/og/<name>.jpg. build.py uses the card whose name matches the page
(home, projects, roofing-system, project-<slug>, ...) and falls back to home.jpg.
Articles get a card from their cover photo; a new article without a card uses its cover photo as is.

Run again after adding a project:  python3 tools/make_og.py
Needs Pillow and fontTools (pip install pillow fonttools brotli).
"""
import io
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
from content import PROJECTS, SERVICES, SITE  # noqa: E402

OUT = SRC / "static" / "img" / "og"
FONTS = SRC / "site" / "files" / "vendor" / "fonts.gstatic.com" / "s" / "poppins" / "v24"
LOGO = SRC / "site" / "files" / "assets" / "media" / "2021" / "07" / "APA-Construction-Logo-300x108.webp"
PROJ = SRC / "static" / "img" / "projects"
MEDIA = SRC / "site" / "files" / "assets" / "media" / "2021" / "08"
W, H = 1200, 630
INK = (32, 38, 46)
AMBER = (251, 176, 59)


def font(name, size):
    """Poppins from the site's own woff2 files (Pillow can't read woff2 directly)."""
    t = TTFont(str(FONTS / f"{name}.woff2"))
    t.flavor = None
    buf = io.BytesIO()
    t.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, size)


BOLD = "pxiByp8kv8JHgFVrLCz7Z1xlFd2JQEk"       # Poppins 700
SEMI = "pxiByp8kv8JHgFVrLEj6Z1xlFd2JQEk"       # Poppins 600
F_TITLE, F_TITLE_S, F_LABEL, F_FOOT = font(BOLD, 62), font(BOLD, 50), font(SEMI, 22), font(SEMI, 24)


def wrap(draw, text, f, width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if draw.textlength(test, font=f) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    return lines + [line]


def card(name, photo, label, title):
    im = ImageOps.fit(Image.open(photo).convert("RGB"), (W, H), Image.LANCZOS, centering=(0.5, 0.45))
    # dark ink fade from the left, so white text reads on any photo
    shade = Image.new("L", (W, 1))
    for x in range(W):
        shade.putpixel((x, 0), int(235 * max(0.0, min(1.0, (0.78 - x / W) / 0.5))))
    shade = shade.resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), INK), im, shade)
    d = ImageDraw.Draw(im)
    # logo on a white badge
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((210, round(logo.height * 210 / logo.width)), Image.LANCZOS)
    d.rounded_rectangle([56, 48, 56 + logo.width + 36, 48 + logo.height + 28], 14, fill="white")
    im.paste(logo, (74, 62), logo)
    # label, title, footer
    f = F_TITLE
    lines = wrap(d, title, f, 620)
    if len(lines) > 3:
        f = F_TITLE_S
        lines = wrap(d, title, f, 620)[:4]
    lh = f.size + 12
    y = H - 110 - lh * len(lines)
    d.text((60, y - 44), label.upper(), font=F_LABEL, fill=AMBER, spacing=0)
    for i, ln in enumerate(lines):
        d.text((58, y + i * lh), ln, font=f, fill="white")
    d.text((60, H - 76), f"Taiping · Perak · Penang     {SITE['phone_display']}", font=F_FOOT, fill=(255, 255, 255))
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f"{name}.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    print("wrote", f"img/og/{name}.jpg")


def proj(slug, n=1):
    return PROJ / slug / f"{n:02d}.webp"


PAGES = [
    ("home", proj("bmi-roofpro-monier-roof", 5), "APA Construction", "Construction & renovation in Taiping, Perak"),
    ("projects", proj(PROJECTS[0]["slug"]), "Our work", "Projects: houses, shop lots, warehouses and roofs"),
    ("projects-gallery", proj("orange-feature-house-renovation", 10), "Our work", "Photo gallery of our jobs"),
    ("company", proj("monier-perspective-reroof", 3), "About us", "A Taiping contractor, from foundations to roof"),
    ("contact-us", proj("taman-sri-kota-shop-unit", 1), "Contact", "Got a site in mind? Book a site survey"),
    ("testimonials", proj("orange-feature-house-renovation", 1), "Reviews", "What our clients say"),
    ("articles", proj("taiping-shop-lot-roof-replacement", 1), "Articles", "Renovation and roofing guides for Perak homes"),
    ("construction", proj("warehouse-slab-steel-frame", 1), "Our services", "Construction: houses, shop lots and factories"),
    ("roofing-system", proj("shop-lot-metal-deck-reroof", 1), "Our services", "Roofing: re-roofing, leaks and waterproofing"),
    ("iron-work", MEDIA / "main-gate-kamunting-1.webp", "Our services", "Iron work: gates, grilles and car porches"),
    ("flooring", proj("orange-feature-house-renovation", 1), "Our services", "Flooring: tiles, mosaic, laminate and concrete"),
    ("furniture", MEDIA / "kitchen-kamunting-2.webp", "Our services", "Built-in kitchen cabinets and furniture"),
]

if __name__ == "__main__":
    for name, photo, label, title in PAGES:
        card(name, photo, label, title)
    svc = {s["slug"]: s["name"] for s in SERVICES}
    for p in PROJECTS:
        if p.get("photos"):
            photo = proj(p["slug"])
        else:
            photo = MEDIA / f"{p['images'][0]}.webp"
        card(f"project-{p['slug']}", photo, " · ".join(svc[s] for s in p["services"]), p["name"])
    import re
    for f in sorted((SRC / "articles").glob("*.md")):
        if f.name.startswith("_"):
            continue
        head = f.read_text().split("---")[1] if f.read_text().startswith("---") else ""
        get = lambda k: (re.search(rf"^{k}:\s*['\"]?(.*?)['\"]?\s*$", head, re.M) or [None, ""])[1]
        cover, title, slug = get("cover"), get("title"), get("slug") or f.stem
        if cover and (SRC / "static" / cover.lstrip("/")).is_file() and get("draft") != "true":
            card(f"articles-{slug}", SRC / "static" / cover.lstrip("/"), "Guide", title)
