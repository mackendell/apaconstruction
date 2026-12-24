#!/usr/bin/env python3
"""Build the APA Construction static site into ./dist. No dependencies.

The pages in src/site/ are hand-edited HTML templates.
This script cleans them up and adds the AI-friendly layer:

  * removes leftover internals (REST links, generator tags, old form scripts)
  * points every URL at local files (relative paths, so it works on any host or sub-folder)
  * replaces SEO tags with clean titles, descriptions, canonical URLs and schema.org JSON-LD
  * writes a Markdown copy of each page, llms.txt, llms-full.txt, sitemap.xml and robots.txt
  * builds article pages from src/articles/*.md in the same look as the rest of the site

    python3 build.py                     # production (apaconstruction.com.my)
    NOINDEX=1 BASE=/apaconstruction/ python3 build.py   # preview: hidden from search engines
"""
import datetime as dt
import html
import json
import os
import posixpath
import re
import shutil
import struct
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
SITE_SRC = SRC / "site"
DIST = ROOT / "dist"
sys.path.insert(0, str(SRC))
from content import COMPANY, EXPECT, FAQ, OVERVIEW_SHORT, PROJECTS, SERVICE_HERO, SERVICES, SHORT_QUOTES, SITE, STEPS, TESTIMONIALS  # noqa: E402

CANONICAL_URL = os.environ.get("CANONICAL_URL", "https://apaconstruction.com.my").rstrip("/")
NOINDEX = os.environ.get("NOINDEX") == "1"
BASE = os.environ.get("BASE", "/")
TODAY = dt.date.today().isoformat()
HOST = "apaconstruction.com.my"
SVC = {s["slug"]: s for s in SERVICES}
BIZ_ID = CANONICAL_URL + "/#business"
WA = f"https://wa.me/{SITE['whatsapp']}"
ADDRESS_LINE = f"{SITE['street']}, {SITE['postcode']} {SITE['city']}, {SITE['state']}, Malaysia"
AREAS_TEXT = "Taiping, Kamunting, the whole of Perak, and Penang"
GEO = {"latitude": 4.837552, "longitude": 100.7422}  # from the original site's schema
esc = html.escape



# URL helpers
SITE_URL = "https://apaconstruction.com.my"
_IMG_EXT = (".jpg", ".jpeg", ".png")


def norm(url, base=SITE_URL + "/"):
    from urllib.parse import urljoin
    url = url.strip().strip("'\"").replace("&#038;", "&").replace("&amp;", "&")
    if url.startswith("//"):
        url = "https:" + url
    return urljoin(base, url)


def local_for(url):
    """Map an absolute asset URL on our domain to its path inside src/site/files. None if it is not a local file."""
    from urllib.parse import urlparse
    p = urlparse(url)
    if p.scheme not in ("http", "https") or p.netloc != HOST:
        return None
    rel = p.path.lstrip("/")
    if not rel.startswith("assets/"):
        return None
    if rel.lower().endswith(_IMG_EXT) and "/media/" in rel:
        rel = rel.rsplit(".", 1)[0] + ".webp"
    return rel


def abs_url(path=""):
    return CANONICAL_URL + "/" + path.lstrip("/")


# ---------- uploads lookup ----------
_uploads = None


def upload(name):
    """Find the copied WebP for an image name like 'iron-work-gallery-img-2'."""
    global _uploads
    if _uploads is None:
        _uploads = {}
        for f in (SITE_SRC / "files" / "assets" / "media").rglob("*.webp"):
            if re.search(r"-\d+x\d+\.webp$", f.name) and not f.name.startswith("APA-Construction-Logo"):
                continue
            key = f.stem.lower().replace("_", "-").replace("-scaled", "")
            _uploads[key] = f.relative_to(SITE_SRC / "files").as_posix()
    return _uploads.get(name.lower().replace("_", "-"))


def svc_photo(name):
    """(full, small) site paths for a service photo: 'proj:<slug>/NN' (a project photo) or an upload name."""
    if name.startswith("proj:"):
        base = "img/projects/" + name[5:]
        return base + ".webp", base + "-s.webp"
    u = upload(name)
    return (u, u) if u else None


def img_abs(name):
    p = svc_photo(name)[0] if svc_photo(name) else None
    return abs_url(p) if p else abs_url(f"img/stock/{name}.webp")


# ---------- project photos ----------
# Photos come from src/projects/*.json, edited in Pages CMS by people who may upload any size or format.
# Our own photos already have a 1600px NN.webp and a 720px NN-s.webp. Anything else is resized and
# converted to WebP here (needs Pillow; GitHub Actions installs it). A bad or missing photo is skipped
# with a warning instead of stopping the build. Every photo box on the site crops to a fixed shape.
FALLBACK_PHOTO = ("img/what-we-do.webp", "img/what-we-do.webp")
_photo_cache = {}


def _resize_to_webp(src_file, out_rel):
    from PIL import Image, ImageOps
    with Image.open(src_file) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if im.width < 80 or im.height < 80:
            raise ValueError(f"too small ({im.width}x{im.height})")
        for suffix, box in (("", (1600, 1600)), ("-s", (720, 2000))):
            out = im.copy()
            out.thumbnail(box, Image.LANCZOS)
            f = DIST / f"{out_rel}{suffix}.webp"
            f.parent.mkdir(parents=True, exist_ok=True)
            out.save(f, "WEBP", quality=82, method=4)
    return f"{out_rel}.webp", f"{out_rel}-s.webp"


def resolve_photo(path):
    """(full, small) site paths for a photo path like /img/projects/x/01.webp, or None if unusable."""
    rel = str(path or "").strip().split("?")[0].lstrip("/")
    if not rel:
        return None
    if rel in _photo_cache:
        return _photo_cache[rel]
    src = next((b / rel for b in (SRC / "static", SITE_SRC / "files") if (b / rel).is_file()), None)
    res = None
    if src is None:
        print(f"WARNING: photo not found, skipped: {path}")
    elif rel.endswith(".webp") and (src.parent / (src.stem + "-s.webp")).is_file():
        res = (rel, rel[:-5] + "-s.webp")
    else:
        try:
            import hashlib
            h = hashlib.sha1(src.read_bytes()).hexdigest()[:8]
            res = _resize_to_webp(src, f"img/projects/auto/{posixpath.splitext(posixpath.basename(rel))[0][:40]}-{h}")
            (DIST / rel).unlink(missing_ok=True)  # the big original is not needed on the live site
        except ImportError:
            print(f"WARNING: Pillow is not installed, so {rel} is used as uploaded (pip install pillow)")
            res = (rel, rel)
        except Exception as e:  # a broken or unsupported file must not stop the build
            print(f"WARNING: photo skipped, could not read {rel}: {e}")
            (DIST / rel).unlink(missing_ok=True)
    _photo_cache[rel] = res
    return res


def proj_photos(p):
    """(full, small, alt) for every photo of a project; the first one is the cover."""
    if "_photos" not in p:
        out = []
        for ph in p.get("photos") or []:
            ph = ph if isinstance(ph, dict) else {"image": ph}
            r = resolve_photo(ph.get("image"))
            if r:
                alt = str(ph.get("alt") or "").strip() or f"{p['name']}, photo {len(out) + 1}"
                out.append((r[0], r[1], alt))
        if not out:
            print(f"WARNING: project {p['slug']} has no usable photos; using a stand-in photo")
            out.append((*FALLBACK_PHOTO, p["name"]))
        p["_photos"] = out
    return p["_photos"]


def proj_cover(p):
    """Small cover image (site path) for cards."""
    return proj_photos(p)[0][1]


def _clean_project(p):
    """Fill gaps and drop bad values so a half-filled project still builds and looks right."""
    def txt(v):
        return str(v).strip() if v is not None else ""
    for k in ("name", "location", "kind", "year", "summary", "meta_desc", "problem_title", "problem", "result_title", "result"):
        p[k] = txt(p.get(k))
    p["location"] = p["location"] or "Perak"
    p["kind"] = p["kind"] or "House"
    p["summary"] = p["summary"] or p["name"]
    for k in ("problem_title", "result_title", "meta_desc"):
        if not p[k]:
            del p[k]
    p["services"] = [s_ for s_ in (p.get("services") or []) if s_ in SVC] or ["construction"]
    p["work"] = [txt(w) for w in (p.get("work") or []) if txt(w)]
    faq = []
    for f in p.get("faq") or []:
        q, a = (txt(f.get("question")), txt(f.get("answer"))) if isinstance(f, dict) else (txt(f[0]), txt(f[1]))
        if q and a:
            faq.append((q, a))
    p["faq"] = faq
    p["video"] = _clean_video(p)
    if not p["video"]:
        del p["video"]
    return p


def _clean_video(p):
    """One optional video per project. 'file' and 'poster' are a bare file name in the project's photo
    folder (older projects) or a site path like /img/projects/uploads/clip.mp4 (Pages CMS)."""
    v = p.get("video")
    if not isinstance(v, dict) or not str(v.get("file") or "").strip():
        return None

    def rel(x):
        x = str(x or "").strip()
        return x.lstrip("/") if "/" in x else (f"img/projects/{p['slug']}/{x}" if x else "")
    src = rel(v["file"])
    if not src.lower().endswith((".mp4", ".webm")) or not (SRC / "static" / src).is_file():
        print(f"WARNING: project {p['slug']}: video not found or not .mp4/.webm, left out: {v['file']}")
        return None
    poster = rel(v.get("poster"))
    if poster.endswith(".webp") and (SRC / "static" / poster).is_file():
        pp = (poster,)  # already a web-ready picture
    else:
        pp = resolve_photo(poster) if poster else None
    shape = str(v.get("shape") or "").lower()
    try:
        w, h = int(v.get("w") or 0), int(v.get("h") or 0)
    except (TypeError, ValueError):
        w = h = 0
    if not (w > 0 and h > 0):
        w, h = {"portrait": (720, 1280), "square": (1080, 1080)}.get(shape, (1280, 720))
    try:
        secs = max(0, int(float(v.get("secs") or 0)))
    except (TypeError, ValueError):
        secs = 0
    return {"src": src, "poster": pp[0] if pp else proj_photos(p)[0][0], "w": w, "h": h, "secs": secs,
            "caption": str(v.get("caption") or "").strip() or f"Video of the job: {p['name']}"}


def proj_services(p):
    return ", ".join(SVC[s]["name"] for s in p["services"])


def proj_place(p):
    loc = p["location"]
    return loc if re.search(r"\b(perak|penang|pinang|malaysia)\b", loc, re.I) else f"{loc}, Perak"


# ---------- Markdown for AI (one per page) ----------
def md_doc(title, desc, path, body):
    return f"# {title}\n\n> {desc}\n\nURL: {abs_url(path)}\n\n{body.strip()}\n"


def services_md():
    return "\n".join(f"- [{s['name']}]({abs_url(s['slug'] + '/')}): {s['lead']}" for s in SERVICES)


def projects_md(items=None):
    return "\n".join(
        f"- [{p['name']}]({abs_url('project/' + p['slug'] + '/')}) ({proj_place(p)}; {p['kind']}; {proj_services(p)}): {p['summary']}"
        for p in (items or PROJECTS))


def testimonials_md():
    return "\n\n".join(f"> {t['text']}\n>\n> — {t['name']}, {t['place']}" for t in TESTIMONIALS)


def expect_md():
    return "\n".join(f"- **{a}:** {b}" for a, b in EXPECT)


def steps_md():
    return "\n".join(f"{i}. **{a}** {b}" for i, (a, b) in enumerate(STEPS, 1))


def faq_md(items):
    return "\n\n".join(f"### {q}\n\n{a}" for q, a in items)


def gallery_md(names, label):
    return "\n".join(f"![{label} — {n.replace('-', ' ')}]({img_abs(n)})" for n in names)


CTA_MD = (f"## Next steps\n\nGot a site in mind? House, shop lot, office or factory: tell us what you need and we will arrange a site survey. WhatsApp or call {SITE['phone_display']} ({WA}), "
          f"email {SITE['email']}, or use the form at {abs_url('contact-us/')}. We work in {AREAS_TEXT}.")


# ---------- schema.org ----------
def business_node(full=True):
    n = {
        "@type": "GeneralContractor", "@id": BIZ_ID, "name": SITE["name"], "legalName": SITE["legal_name"],
        "url": abs_url(), "logo": img_abs("apa-construction-logo-300x108"),
        "image": abs_url("img/og/home.jpg"), "description": SITE["description"],
        "telephone": SITE["phone_e164"], "email": SITE["email"],
        "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "postalCode": SITE["postcode"],
                    "addressLocality": SITE["city"], "addressRegion": SITE["state"], "addressCountry": SITE["country"]},
        "geo": {"@type": "GeoCoordinates", **GEO},
        "areaServed": [
            {"@type": "City", "name": "Taiping", "containedInPlace": {"@type": "State", "name": "Perak"}},
            {"@type": "City", "name": "Kamunting", "containedInPlace": {"@type": "State", "name": "Perak"}},
            {"@type": "State", "name": "Perak", "containedInPlace": {"@type": "Country", "name": "Malaysia"}},
            {"@type": "State", "name": "Penang", "containedInPlace": {"@type": "Country", "name": "Malaysia"}},
        ],
        "hasMap": SITE["maps_url"], "sameAs": [SITE["facebook"]],
        "contactPoint": {"@type": "ContactPoint", "telephone": SITE["phone_e164"], "contactType": "sales",
                         "availableLanguage": ["en", "ms", "zh"], "areaServed": "MY"},
    }
    if full:
        n["knowsAbout"] = [i for s in SERVICES for i in s["items"]]
        n["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Construction and renovation services",
                                "itemListElement": [{"@type": "Offer", "itemOffered": {"@id": abs_url(s["slug"] + "/#service")}} for s in SERVICES]}
        n["review"] = [{"@type": "Review", "author": {"@type": "Person", "name": t["name"]}, "reviewBody": t["text"],
                        "reviewRating": {"@type": "Rating", "ratingValue": 5, "bestRating": 5}} for t in TESTIMONIALS]
    return n


def service_node(s):
    return {"@type": "Service", "@id": abs_url(s["slug"] + "/#service"), "name": s["name"], "serviceType": s["name"],
            "description": s["lead"] + " " + s["know"], "provider": {"@id": BIZ_ID}, "url": abs_url(s["slug"] + "/"),
            "areaServed": ["Taiping", "Kamunting", "Perak", "Penang"],
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": s["name"],
                                "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": i}} for i in s["items"]]},
            "image": [img_abs(n) for n in s["gallery"]]}


def faq_node(items):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def graph(path, title, desc, crumbs, extra=(), page_type="WebPage", image=None):
    canonical = abs_url(path)
    bc = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(p)} for i, (p, n) in enumerate(crumbs)]}
    g = [{"@type": "WebSite", "@id": abs_url("#website"), "url": abs_url(), "name": SITE["name"], "publisher": {"@id": BIZ_ID}, "inLanguage": "en-MY"},
         business_node(full=(path == "")),
         {"@type": page_type, "@id": canonical + "#webpage", "url": canonical, "name": title, "description": desc,
          "isPartOf": {"@id": abs_url("#website")}, "about": {"@id": BIZ_ID}, "breadcrumb": bc,
          "primaryImageOfPage": image or abs_url("img/og/home.jpg"), "inLanguage": "en-MY", "dateModified": TODAY},
         *extra]
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":"))


# ---------- page metadata (titles, descriptions, Markdown, schema) ----------
HOME = [("", "Home")]
META = {}  # site path -> dict


def meta(path, title, desc, md, crumbs, **kw):
    META[path] = dict(title=title, desc=desc, md=md, crumbs=crumbs, **kw)


def define_pages():
    meta("", "APA Construction: Building & Renovation Contractor, Taiping",
         f"Taiping contractor for houses, shop lots and factories: building, roofing, iron work, floors and built-in furniture in Perak and Penang. WhatsApp {SITE['phone_display']}.",
         md_doc("APA Construction — Construction & Renovation Contractor in Taiping, Perak & Penang", SITE["description"], "", f"""## About

{COMPANY['about']}

- Phone / WhatsApp: {SITE['phone_display']} ({WA})
- Email: {SITE['email']}
- Address: {ADDRESS_LINE}
- Areas served: {AREAS_TEXT}

## Services

{services_md()}

## Recent projects

{projects_md()}

## Testimonials

{testimonials_md()}

## FAQ

{faq_md(FAQ)}

{CTA_MD}"""), HOME, extra=[faq_node(FAQ)])

    for s in SERVICES:
        path = s["slug"] + "/"
        rel = [p for p in PROJECTS if s["slug"] in p["services"]]
        body = "\n\n".join(s["overview"])
        meta(path, s["seo_title"], s["seo_desc"],
             md_doc(f"{s['name']} — APA Construction", s["lead"], path, (f"{s['badge']}.\n\n" if s.get("badge") else "") + f"""## What you need to know

{s['know']}

## Service overview

{body}

## {s['name']} services we offer

{s['list_intro']}

{chr(10).join('- ' + i for i in s['items'])}

Areas served: {AREAS_TEXT}.

## Photos

{gallery_md(s['gallery'], s['name'])}

{('## Related projects' + chr(10) + chr(10) + projects_md(rel)) if rel else ''}

## How it works

{steps_md()}

## What to expect

{expect_md()}

{CTA_MD}"""), HOME + [(path, s["name"])], extra=[service_node(s)], image=img_abs(s["gallery"][0]))

    meta("company/", "About APA Construction, Contractor in Taiping, Perak",
         "Meet APA Construction PLT, a Taiping contractor building and renovating houses, shop lots, offices and factories. Certified BMI RoofPro roofing installer.",
         md_doc("About APA Construction", COMPANY["vision"], "company/", f"""{COMPANY['about']}

Based in Taiping, we serve {AREAS_TEXT}.

## Vision

{COMPANY['vision']}

## Mission

{COMPANY['mission']}

## What to expect

{expect_md()}

## Testimonials

{testimonials_md()}

{CTA_MD}"""), HOME + [("company/", "Company")], page_type="AboutPage", extra=[business_node(True)])

    meta("contact-us/", "Contact APA Construction | Site Survey in Taiping, Perak",
         f"Book a site survey with APA Construction. WhatsApp or call {SITE['phone_display']}, email {SITE['email']}. Workshop in Tupai, Taiping; jobs across Perak and Penang.",
         md_doc("Contact APA Construction", "How to reach APA Construction for a quote.", "contact-us/", f"""- WhatsApp: {WA} ({SITE['phone_display']})
- Phone: {SITE['phone_e164']}
- Email: {SITE['email']}
- Office: {ADDRESS_LINE}
- Directions: {SITE['maps_url']}
- Facebook: {SITE['facebook']}
- Areas served: {AREAS_TEXT}

When asking for a quote, share: the service you need ({', '.join(s['name'] for s in SERVICES)}), your name, phone number, the site address, and a short description of the job.

## How it works

{steps_md()}"""), HOME + [("contact-us/", "Contact")], page_type="ContactPage", extra=[business_node(False)])

    meta("projects/", "Construction & Roofing Projects in Perak | APA Construction",
         f"{len(PROJECTS)} real jobs by APA Construction in Taiping and Perak: re-roofs, leak repairs, shop lots, a warehouse and house renovations, with photos and what we did.",
         md_doc("Projects — APA Construction", "Recently completed construction and renovation projects.", "projects/", projects_md() + "\n\n" + CTA_MD),
         HOME + [("projects/", "Projects")], page_type="CollectionPage",
         extra=[{"@type": "ItemList", "name": "APA Construction projects", "numberOfItems": len(PROJECTS),
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": abs_url(f"project/{p['slug']}/"), "name": p["name"]} for i, p in enumerate(PROJECTS)]}])

    names = list(dict.fromkeys([n for s in SERVICES for n in s["gallery"] if not n.startswith("proj:")]))
    meta("projects-gallery/", "Photo Gallery of Our Jobs | APA Construction, Taiping",
         "Photos from APA Construction's own jobs in Taiping and Perak: roofs, shop lots, a warehouse, gates, kitchens and house renovations, grouped by project.",
         md_doc("Project gallery — APA Construction", "Photos of APA Construction's own work.", "projects-gallery/",
                "\n\n".join(f"## {p['name']}\n\n" + "\n".join(f"![{alt}]({abs_url(full)})" for full, _, alt in proj_photos(p)) for p in PROJECTS)
                + "\n\n## More photos\n\n" + gallery_md(names, "APA Construction work")),
         HOME + [("projects/", "Projects"), ("projects-gallery/", "Gallery")], page_type="CollectionPage")

    for p in PROJECTS:
        path = f"project/{p['slug']}/"
        photos = proj_photos(p)
        facts = [f"- Location: {proj_place(p)}, Malaysia", f"- Building: {p['kind']}", f"- Work: {proj_services(p)}"]
        if p.get("year"):
            facts.append(f"- Year: {p['year']}")
        facts.append("- Contractor: APA Construction, Taiping")
        video = p.get("video")
        video_url = abs_url(video["src"]) if video else ""
        body = "\n".join(facts) + f"""

## {p.get('problem_title', 'The problem')}

{p.get('problem', '')}

## What we did

{chr(10).join('- ' + w for w in p.get('work', []))}

## {p.get('result_title', 'The result')}

{p.get('result', '')}
""" + (f"\n## Video\n\n{video['caption']} ({video['secs']} seconds): {video_url}\n" if video else "") + (
            "\n## Questions\n\n" + faq_md(p["faq"]) + "\n" if p.get("faq") else "") + "\n## Photos\n\n" + "\n".join(f"![{alt}]({abs_url(full)})" for full, _, alt in photos) + "\n\n" + CTA_MD
        extra = [{"@type": "CreativeWork", "@id": abs_url(path) + "#project", "name": p["name"], "description": p["summary"], "creator": {"@id": BIZ_ID},
                  "locationCreated": {"@type": "Place", "name": f"{proj_place(p)}, Malaysia"}, "genre": p["kind"],
                  "about": [{"@id": abs_url(s_ + "/#service")} for s_ in p["services"]],
                  "image": [abs_url(full) for full, _, _ in photos], "url": abs_url(path),
                  **({"dateCreated": p["year"]} if p.get("year") else {})}]
        if video:
            extra.append({"@type": "VideoObject", "name": p["name"], "description": video["caption"], **({"duration": f"PT{video['secs']}S"} if video["secs"] else {}),
                          "thumbnailUrl": abs_url(video["poster"]),
                          "contentUrl": abs_url(video["src"]), "uploadDate": f"{p.get('year', TODAY[:4])}-01-01"})
        if p.get("faq"):
            extra.append(faq_node(p["faq"]))
        meta(path, f"{p['name']} | APA Construction", p.get("meta_desc") or p["summary"], md_doc(p["name"], p["summary"], path, body),
             HOME + [("projects/", "Projects"), (path, p["name"])], image=abs_url(photos[0][0]), extra=extra)

    meta("testimonials/", "Reviews from Taiping Homeowners | APA Construction",
         "What homeowners in Taiping and Kamunting say about APA Construction: a cooler house after roof insulation, a house still crack-free after 7 years, and more.",
         md_doc("Client testimonials — APA Construction", "What our clients say about APA Construction.", "testimonials/", testimonials_md() + "\n\n" + CTA_MD),
         HOME + [("testimonials/", "Testimonials")])

    for slug, title in (("privacy-policy", "Privacy Policy"), ("terms-and-conditions", "Terms and Conditions")):
        body = (SRC / "content" / f"{slug}.html").read_text().replace(" (361.49 km)", "")
        text = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n\n", body, flags=re.S)
        text = re.sub(r"<li[^>]*>", "- ", text)
        text = re.sub(r"</li>\s*", "\n", text)
        text = re.sub(r"</ul>\s*", "\n", text)
        text = re.sub(r"<br\s*/?>", "\n", text)
        text = re.sub(r"</p>\s*", "\n\n", text)
        text = re.sub(r"<strong>(.*?)</strong>", r"**\1**", text, flags=re.S)
        text = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"[\2](\1)", text, flags=re.S)
        text = re.sub(r"\n{3,}", "\n\n", html.unescape(re.sub(r"<[^>]+>", "", text)))
        desc = {"privacy-policy": "How APA Construction PLT in Taiping handles your personal data under Malaysia's PDPA 2010, in English and Bahasa Malaysia.",
                "terms-and-conditions": "Terms for using the APA Construction website: prices are guides only, the signed quotation applies, Malaysian law."}[slug]
        meta(f"{slug}/", f"{title} | APA Construction", desc,
             md_doc(title, desc, f"{slug}/", text), HOME + [(f"{slug}/", title)], lastmod="2026-12-21")


# ---------- HTML clean-up ----------
JUNK = [
    r"<link rel=['\"]dns-prefetch['\"][^>]*>\s*",
    r"<meta name=\"robots\"[^>]*>\s*",
    r"<link rel=\"canonical\"[^>]*>\s*",
    r"<meta (?:property|name)=\"(?:og|twitter|article):[^\"]*\"[^>]*>\s*",
    r"<meta name=\"description\"[^>]*>\s*",
    r"<!--(?!\[if).*?-->",  # HTML comments
]


def up_from(key):
    """Relative prefix from a page folder back to the site root ('' for the home page)."""
    return "../" * key.count("/")


def rewrite_url(u, key, missing):
    raw = u
    if not u.strip() or u.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
        return u
    a = norm(u)
    p = urlparse(a)
    if p.netloc == HOST and not p.path.startswith("/assets/"):
        path = p.path.lstrip("/")
        if path and not path.endswith("/") and "." not in posixpath.basename(path):
            path += "/"
        link = (up_from(key) + path) or "./"
        return link + (("#" + p.fragment) if p.fragment else "")
    rel = local_for(a)
    if rel is None:
        return raw
    if not (SITE_SRC / "files" / rel).exists():
        missing.add(a)
        return raw
    return up_from(key) + rel


def localize(h, key, missing):
    def attr(m):
        return f'{m.group(1)}={m.group(2)}{rewrite_url(m.group(3), key, missing)}{m.group(2)}'
    h = re.sub(r'\b(href|src|data-src|data-original-src|action|poster)=(["\'])([^"\']*)\2', attr, h)

    def srcset(m):
        parts = []
        for part in m.group(2).split(","):
            bits = part.strip().split()
            if bits:
                bits[0] = rewrite_url(bits[0], key, missing)
                parts.append(" ".join(bits))
        return f'srcset={m.group(1)}{", ".join(parts)}{m.group(1)}'
    h = re.sub(r'srcset=(["\'])([^"\']+)\1', srcset, h)
    return re.sub(r"url\(\s*(['\"]?)([^)'\"]+)\1\s*\)", lambda m: f"url({m.group(1)}{rewrite_url(m.group(2), key, missing)}{m.group(1)})", h)


def fit_title(t, limit=62):
    """Search results show about 60 characters: drop " | APA Construction" when the title is already long (the site name shows separately)."""
    suffix = " | APA Construction"
    return t[: -len(suffix)] if len(t) > limit and t.endswith(suffix) else t


def share_image(key, m):
    """Link-preview picture: the page's own card from tools/make_og.py, else its own photo, else the home card."""
    name = "home" if key == "" else key.rstrip("/").replace("/", "-")
    if (SRC / "static" / "img" / "og" / f"{name}.jpg").is_file():
        return abs_url(f"img/og/{name}.jpg")
    return m.get("image") or abs_url("img/og/home.jpg")


def head_tags(key, m):
    robots = "noindex,nofollow" if NOINDEX else "index,follow,max-image-preview:large"
    image = share_image(key, m)
    return "\n".join([
        f'<meta name="description" content="{esc(m["desc"])}">',
        f'<meta name="robots" content="{robots}">',
        *[f'<link rel="preload" as="font" type="font/woff2" crossorigin href="{up_from(key)}vendor/fonts.gstatic.com/s/poppins/v24/{f}.woff2">'
          for f in ("pxiEyp8kv8JHgFVrJJfecnFHGPc", "pxiByp8kv8JHgFVrLEj6Z1xlFd2JQEk", "pxiByp8kv8JHgFVrLCz7Z1xlFd2JQEk")],  # Poppins 400/600/700 latin
        f'<link rel="icon" href="{up_from(key)}favicon.ico" sizes="48x48">',
        f'<link rel="icon" type="image/png" href="{up_from(key)}img/icon/icon-32.png" sizes="32x32">',
        f'<link rel="icon" type="image/png" href="{up_from(key)}img/icon/icon-192.png" sizes="192x192">',
        f'<link rel="apple-touch-icon" href="{up_from(key)}img/icon/apple-touch-icon.png">',
        f'<link rel="canonical" href="{abs_url(key)}">',
        '<link rel="alternate" type="text/markdown" href="index.md" title="Markdown version of this page">',
        f'<link rel="alternate" type="text/plain" href="{up_from(key)}llms.txt" title="llms.txt">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{SITE["name"]}">',
        f'<meta property="og:title" content="{esc(fit_title(m["title"]))}">',
        f'<meta property="og:description" content="{esc(m["desc"])}">',
        f'<meta property="og:url" content="{abs_url(key)}">',
        f'<meta property="og:image" content="{image}">',
        *([f'<meta property="og:image:width" content="1200">', f'<meta property="og:image:height" content="630">'] if "/img/og/" in image else []),
        f'<meta property="og:image:alt" content="{esc(m["title"])}">',
        f'<meta name="twitter:image" content="{image}">',
        '<meta property="og:locale" content="en_MY">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="geo.region" content="MY-08"><meta name="geo.placename" content="Taiping, Perak">',
        f'<script type="application/ld+json">{graph(key, m["title"], m["desc"], m["crumbs"], m.get("extra", ()), m.get("page_type", "WebPage"), image)}</script>',
    ])


def transform(h, key, m, missing):
    """Clean leftovers, add SEO/AI tags, and point URLs at local files."""
    for pat in JUNK:
        h = re.sub(pat, "", h, flags=re.S)
    h = re.sub(r'(<span class="apa-year">)\d{4}(</span>)', lambda mm: mm.group(1) + str(dt.date.today().year) + mm.group(2), h)
    h = re.sub(r"<title>.*?</title>", lambda _: f"<title>{esc(fit_title(m['title']))}</title>", h, count=1, flags=re.S)
    h = h.replace('<html lang="en-US"', '<html lang="en-MY"', 1)
    h = h.replace("</title>", "</title>\n" + head_tags(key, m), 1)
    # all styles are in one site.css (built in main)
    h = h.replace("</head>", f'<link rel="stylesheet" href="https://{HOST}/site.css">\n</head>', 1)
    h = localize(h, key, missing)
    # the canonical link must stay absolute (localize made it relative)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', lambda _: f'<link rel="canonical" href="{abs_url(key)}">', h, count=1)
    # the header is fixed from the first paint (the script adds the same class later), so the page never jumps up
    h = h.replace('class="bx-header-wrapper bx-sticky-header bx-overlay-header bx-header"',
                  'class="bx-header-wrapper bx-sticky-header bx-overlay-header bx-header bx-sticky-header-active"')
    # home photo strips: a 480px copy for phones (tiles are 227px wide there, 360px on bigger screens)
    h = re.sub(r'<img src="([^"]*img/stock/hero-\d\d)\.webp"',
               lambda mm: f'<img src="{mm.group(1)}.webp" srcset="{mm.group(1)}-s.webp 480w, {mm.group(1)}.webp 720w" sizes="(max-width: 767px) 227px, 360px"', h)
    # icon sprite: keep only the icons the page uses
    used = set(re.findall(r'<use[^>]*href="#([^"]+)"', h))
    h = re.sub(r'<symbol id="([^"]+)".*?</symbol>', lambda mm: mm.group(0) if mm.group(1) in used else "", h, flags=re.S)
    # one <main> landmark: everything between the header and the footer
    if "<main" not in h and '<section id="section-8-10"' in h:
        h = h.replace("</header>", "</header>\n<main id=\"main\">", 1)
        h = h.replace('<section id="section-8-10"', '</main>\n<section id="section-8-10"', 1)
    return re.sub(r"\n\s*\n+", "\n", h)


# ---------- service pages: new main content inside the shared header/footer ----------
CHECK_SVG = '<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def webp_dims(rel):
    """Width and height of a WebP under dist-to-be (src/site/files or src/static)."""
    for base in (SRC / "static", SITE_SRC / "files", DIST):
        f = base / rel
        if f.is_file():
            b = f.read_bytes()[:30]
            if b[12:16] == b"VP8 ":
                w, h = struct.unpack("<HH", b[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if b[12:16] == b"VP8X":
                return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
            if b[12:16] == b"VP8L":
                bits = struct.unpack("<I", b[21:25])[0]
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return 1200, 900


def site_img(rel, alt, cls="", eager=False, small=None, sizes=""):
    """<img> for a site file. With small (a smaller copy) the browser picks the size it needs."""
    w, h = webp_dims(rel)
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    pick = ""
    if small and small != rel:
        pick = f' srcset="https://{HOST}/{small} {webp_dims(small)[0]}w, https://{HOST}/{rel} {w}w" sizes="{sizes or "100vw"}"'
    return f'<img src="https://{HOST}/{small or rel}"{pick} width="{w}" height="{h}" alt="{esc(alt)}" decoding="async"{load}{c}>'


def service_main(s):
    name, slug = s["name"], s["slug"]
    gal = [svc_photo(n) for n in s["gallery"] if svc_photo(n)]
    hero_rel, hero_small = svc_photo(SERVICE_HERO[slug]) if slug in SERVICE_HERO else gal[0]
    wa = f"{WA}?text=" + __import__("urllib.parse").parse.quote(f"Hi APA Construction, I'd like a site survey for {name.lower()}.")
    paras = "".join(f"<p>{inline(p)}</p>" for p in OVERVIEW_SHORT.get(slug, s["overview"]))
    items = "".join(f"<li>{CHECK_SVG}<span>{esc(i)}</span></li>" for i in s["items"])
    photos = "".join(f'<a class="apa-svc-photo" href="https://{HOST}/{full}" aria-label="Open photo {i + 1} of {name.lower()} work">{site_img(small, f"{name} work by APA Construction, photo {i + 1}")}</a>'
                     for i, (full, small) in enumerate(gal))
    rel = [p for p in PROJECTS if slug in p["services"]]
    projects = "".join(project_card(p) for p in rel[:3])
    steps = "".join(f'<li><span class="apa-svc-step-n" aria-hidden="true">{i}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(STEPS, 1))
    why = "".join(f"<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>" for a, b in EXPECT)
    quotes = "".join(
        f'<figure class="apa-svc-quote"><blockquote><p>{esc(SHORT_QUOTES[t["name"]])}</p></blockquote>'
        f'<figcaption>{site_img(upload(t["img"]) or "", t["name"], "apa-svc-avatar") if upload(t["img"]) else ""}<span><strong>{esc(t["name"])}</strong>{esc(t["place"])}</span></figcaption></figure>'
        for t in TESTIMONIALS[:3])
    others = "".join(f'<a href="https://{HOST}/{o["slug"]}/">{esc(o["name"])}</a>' for o in SERVICES if o is not s)
    return f"""<main id="apa-main" class="apa-svc-page">
<section class="apa-svc apa-svc-hero"><div class="apa-svc-wrap apa-svc-hero-grid">
<div class="apa-svc-hero-text">
<nav class="apa-svc-crumbs" aria-label="Breadcrumb"><a href="https://{HOST}/">Home</a><span aria-hidden="true"> / </span><span>{esc(name)}</span></nav>
<p class="apa-label">Our services</p>
<h1>{esc(name)}</h1>
<p class="apa-svc-lead">{esc(s["lead"])}</p>
<div class="apa-svc-actions"><button type="button" class="btn btn-cta rounded fw-bold">Request a site survey</button><a class="apa-svc-wa" href="{wa}">WhatsApp {SITE["phone_display"]}</a></div>
<p class="apa-svc-area">We work in {AREAS_TEXT}.</p>
{f'<p class="apa-svc-badge"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8.5 12l2.5 2.5 4.5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>{esc(s["badge"])}</span></p>' if s.get("badge") else ""}
</div>
<figure class="apa-svc-hero-img">{site_img(hero_rel, f"{name} work", eager=True, small=hero_small, sizes="(max-width: 991px) calc(100vw - 40px), 540px")}</figure>
</div></section>

<section class="apa-svc apa-svc-soft"><div class="apa-svc-wrap apa-svc-split">
<div class="apa-svc-overview"><p class="apa-label">Service overview</p><h2>How we handle {esc(name.lower())}</h2>{paras}</div>
<aside class="apa-svc-note"><svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.4 1 1.1 1 1.8V16h5v-.3c0-.7.4-1.4 1-1.8A6 6 0 0 0 12 3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
<h2>What you need to know</h2><p>{esc(s["know"])}</p></aside>
</div></section>

<section class="apa-svc"><div class="apa-svc-wrap">
<div class="apa-svc-head"><p class="apa-label">What's included</p><h2>{esc(name)} services</h2><p>{esc(s["list_intro"])}</p></div>
<ul class="apa-svc-items">{items}</ul>
</div></section>

<section class="apa-svc apa-svc-soft"><div class="apa-svc-wrap">
<div class="apa-svc-head"><p class="apa-label">Our work</p><h2>Photos from our {esc(name.lower())} jobs</h2></div>
<div class="apa-svc-gallery">{photos}</div>
{f'<h3 class="apa-svc-projects-title">{esc(name)} projects</h3><div class="apa-card-grid apa-proj-grid apa-svc-projects">{projects}</div>' if projects else ''}
{f'<p class="apa-svc-more-link"><a href="https://{HOST}/projects/">See all {len(rel)} {esc(name.lower())} projects</a></p>' if len(rel) > 3 else ''}
</div></section>

<section class="apa-svc"><div class="apa-svc-wrap">
<div class="apa-svc-head"><p class="apa-label">How it works</p><h2>From first message to finished job</h2></div>
<ol class="apa-svc-steps">{steps}</ol>
</div></section>

<section class="apa-svc apa-svc-soft"><div class="apa-svc-wrap apa-svc-why-grid">
<div class="apa-svc-head apa-svc-head-left"><p class="apa-label">Why APA</p><h2>What to expect when you hire us</h2></div>
<div class="apa-svc-why">{why}</div>
</div></section>

<section class="apa-svc"><div class="apa-svc-wrap">
<div class="apa-svc-head"><p class="apa-label">Clients</p><h2>What homeowners in Taiping say</h2></div>
<div class="apa-svc-quotes">{quotes}</div>
<p class="apa-svc-more-link"><a href="https://{HOST}/testimonials/">Read all reviews</a></p>
<nav class="apa-svc-others" aria-label="Other services"><span>Other services:</span>{others}</nav>
</div></section>
</main>
"""


# ---------- articles (src/articles/*.md) in the policy-page look ----------
def inline(text):
    t = esc(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<em>\1</em>", t)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{fix_href(m.group(2))}">{m.group(1)}</a>', t)


def fix_href(h):
    return f"https://{HOST}{h}" if h.startswith("/") else h  # made relative later by localize()


def md_to_html(md):
    out, para, lst, ltype = [], [], [], None

    def flush():
        nonlocal para, lst, ltype
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para = []
        if lst:
            out.append(f"<{ltype}>" + "".join(f"<li>{inline(i)}</li>" for i in lst) + f"</{ltype}>")
            lst, ltype = [], None

    for line in md.splitlines():
        s = line.strip()
        if not s:
            flush()
            continue
        if m := re.match(r"(#{2,4})\s+(.*)", s):
            flush()
            n = len(m.group(1))
            hid = re.sub(r"[^a-z0-9]+", "-", m.group(2).lower()).strip("-")
            out.append(f'<h{n} id="{hid}">{inline(m.group(2))}</h{n}>')
            continue
        if m := re.match(r"!\[([^\]]*)\]\(([^)]+)\)", s):
            flush()
            src = m.group(2)
            if (SRC / "static" / src.lstrip("/")).is_file():
                pass  # our own image (src/static), e.g. article diagrams
            elif src.startswith("/img/"):
                found = upload(Path(src).stem)
                if not found:
                    raise SystemExit(f"Article image not found: {src}")
                src = "/" + found
            elif src.startswith("/") and not (SITE_SRC / "files" / src.lstrip("/")).exists():
                raise SystemExit(f"Article image not found: {src}")
            kind = " apa-figure-diagram" if "/img/articles/" in src else ""
            out.append(f'<figure class="apa-figure{kind}"><img src="{fix_href(src)}" alt="{esc(m.group(1))}" loading="lazy" decoding="async">'
                       f'<figcaption>{esc(m.group(1))}</figcaption></figure>')
            continue
        if m := re.match(r"([-*]|\d+\.)\s+(.*)", s):
            t = "ol" if m.group(1)[0].isdigit() else "ul"
            if para or (ltype and ltype != t):
                flush()
            ltype = t
            lst.append(m.group(2))
            continue
        if s.startswith(">"):
            flush()
            out.append(f"<blockquote><p>{inline(s.lstrip('> '))}</p></blockquote>")
            continue
        if lst:
            flush()
        para.append(s)
    flush()
    return "\n".join(out)


def _yaml_value(v):
    """One front matter value: quoted or plain string, true/false, or a [a, b] list (joined with commas)."""
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return re.sub(r'\\(.)', r"\1", v[1:-1])
    if v.startswith("[") and v.endswith("]"):
        return ", ".join(_yaml_value(x) for x in v[1:-1].split(",") if x.strip())
    return v


def read_article(f):
    """Read an article: YAML front matter (hand-written or saved by Pages CMS) plus a Markdown body."""
    raw = f.read_text().replace("\r\n", "\n")
    m_ = {}
    if m := re.match(r"---\n(.*?)\n---\n?", raw, re.S):
        lines = m.group(1).split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            km = re.match(r"([A-Za-z_][\w-]*):\s?(.*)$", line)
            i += 1
            if not km:
                continue
            k, v = km.group(1), km.group(2).strip()
            if v in (">", ">-", ">+", "|", "|-", "|+"):          # block scalar: following indented lines
                block = []
                while i < len(lines) and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                    block.append(lines[i].strip()); i += 1
                v = ("\n" if v.startswith("|") else " ").join(b for b in block if b).strip()
                m_[k] = v
                continue
            if v == "":                                          # block list: "- item" lines
                items = []
                while i < len(lines) and re.match(r"\s*-\s+", lines[i]):
                    items.append(_yaml_value(re.sub(r"^\s*-\s+", "", lines[i]))); i += 1
                m_[k] = ", ".join(items)
                continue
            m_[k] = _yaml_value(v)
        raw = raw[m.end():]
    # web address: the "slug" field if filled in, otherwise the file name (made from the title by Pages CMS)
    m_["slug"] = re.sub(r"[^a-z0-9]+", "-", (str(m_.get("slug") or "").strip() or f.stem).lower()).strip("-") or "article"
    for k in ("featured", "draft"):
        if k in m_:
            m_[k] = "true" if m_[k].lower() in ("true", "yes", "1") else "false"
    m_["body"] = raw.strip()
    return m_


def policy_page(title, inner_html, crumb=None):
    """Reuse the policy page layout with new content."""
    t = (SITE_SRC / "pages" / "privacy-policy" / "index.html").read_text()
    t = re.sub(r'(<h1 id="headline-5-182"[^>]*><span[^>]*>).*?(</span></h1>)', lambda m: m.group(1) + esc(title) + m.group(2), t, count=1, flags=re.S)
    t = re.sub(r"(<div id='inner_content-3-182' class='b-inner-content'>).*?(</div></div></section>)",
               lambda m: m.group(1) + inner_html + m.group(2), t, count=1, flags=re.S)
    if crumb:
        t = re.sub(r'(<span class="last">)[^<]*(</span>)', lambda m: m.group(1) + crumb + m.group(2), t, count=1)
    return t


PIN_SVG = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg>'


def project_card(p, heading="h3", eager=False):
    """One project card (Projects page, home page, service pages, related projects)."""
    rel = proj_cover(p)
    w, h = webp_dims(rel)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<article class="apa-card apa-proj-card" data-services="{" ".join(p["services"])}">'
            f'<div class="apa-card-img"><img src="https://{HOST}/{rel}" width="{w}" height="{h}" alt="" {load} decoding="async"></div>'
            f'<div class="apa-card-body"><p class="apa-card-meta"><span class="apa-card-topic">{esc(proj_services(p))}</span></p>'
            f'<{heading}><a class="apa-card-link" href="https://{HOST}/project/{p["slug"]}/">{esc(p["name"])}</a></{heading}>'
            f'<p class="apa-proj-where">{PIN_SVG}<span>{esc(proj_place(p))} · {esc(p["kind"])}</span></p>'
            f'<p class="apa-card-desc">{esc(p["summary"])}</p><p class="apa-card-more" aria-hidden="true">View project</p></div></article>')


def project_main(p):
    photos = proj_photos(p)
    name = p["name"]
    v = p.get("video")
    vtile = ""
    if v:
        base = f"https://{HOST}/"
        pw, ph = webp_dims(v["poster"])
        vlen = f"{v['secs'] // 60}:{v['secs'] % 60:02d}"
        vtile = (f'<a class="apa-proj-photo apa-proj-photo-main apa-proj-vtile" href="{base}{v["src"]}" data-video="1" data-poster="{base}{v["poster"]}" '
                 f'data-w="{v["w"]}" data-h="{v["h"]}" data-caption="{esc(v["caption"])}" aria-label="Play video: {esc(v["caption"])}{f", {vlen}" if v["secs"] else ""}">'
                 f'<img src="{base}{v["poster"]}" width="{pw}" height="{ph}" alt="" decoding="async" fetchpriority="high">'
                 f'<span class="apa-play" aria-hidden="true"><svg viewBox="0 0 24 24" width="26" height="26"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span>'
                 + (f'<span class="apa-vlen" aria-hidden="true">{vlen}</span>' if v["secs"] else "") + '</a>')
    shift = 1 if v else 0
    tiles = vtile + "".join(
        f'<a class="apa-proj-photo{" apa-proj-photo-main" if i == 0 and not v else ""}{" apa-proj-photo-extra" if i + shift > 4 else ""}" href="https://{HOST}/{full}" aria-label="Open full-size photo: {esc(alt)}">'
        f'<img src="https://{HOST}/{small}" width="{webp_dims(small)[0]}" height="{webp_dims(small)[1]}" alt="{esc(alt)}" decoding="async" {"fetchpriority=" + chr(34) + "high" + chr(34) if i == 0 and not v else "loading=" + chr(34) + "lazy" + chr(34)}></a>'
        for i, (full, small, alt) in enumerate(photos))
    media_count = len(photos) + shift
    facts = [("Location", esc(proj_place(p))), ("Building", esc(p["kind"])),
             ("Work", ", ".join(f'<a href="https://{HOST}/{s_}/">{esc(SVC[s_]["name"])}</a>' for s_ in p["services"]))]
    if p.get("year"):
        facts.append(("Year", esc(p["year"])))
    facts_html = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts)
    work = "".join(f"<li>{CHECK_SVG}<span>{esc(w)}</span></li>" for w in p.get("work", []))
    story = ""
    if p.get("problem"):
        story += f'<h2>{esc(p.get("problem_title", "The problem"))}</h2><p>{esc(p["problem"])}</p>'
    story += f'<h2>What we did</h2><ul class="apa-proj-work">{work}</ul>'
    if p.get("result"):
        story += f'<h2>{esc(p.get("result_title", "The result"))}</h2><p>{esc(p["result"])}</p>'
    video = ""
    faq = ""
    if p.get("faq"):
        faq = ('<section class="apa-svc"><div class="apa-svc-wrap apa-proj-narrow"><h2>Questions about this job</h2><div class="apa-proj-faq">'
               + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in p["faq"]) + "</div></div></section>")
    related = [o for o in PROJECTS if o is not p and set(o["services"]) & set(p["services"])][:3]
    if len(related) < 3:
        related += [o for o in PROJECTS if o is not p and o not in related][:3 - len(related)]
    wa = f"{WA}?text=" + __import__("urllib.parse").parse.quote(f"Hi APA Construction, I saw the project \"{name}\" on your website and I'd like a site survey.")
    return f"""<main id="apa-main" class="apa-svc-page apa-proj-page">
<section class="apa-svc apa-proj-hero"><div class="apa-svc-wrap">
<nav class="apa-svc-crumbs" aria-label="Breadcrumb"><a href="https://{HOST}/">Home</a><span aria-hidden="true"> / </span><a href="https://{HOST}/projects/">Projects</a><span aria-hidden="true"> / </span><span>{esc(name)}</span></nav>
<p class="apa-label">{esc(proj_services(p))}</p>
<h1>{esc(name)}</h1>
<p class="apa-svc-lead apa-proj-lead">{esc(p["summary"])}</p>
<dl class="apa-proj-facts">{facts_html}</dl>
<div class="apa-proj-gallery apa-proj-gallery-n{min(media_count, 5)}" id="apa-proj-gallery">{tiles}</div>
{f'<p class="apa-proj-more-wrap"><button type="button" class="apa-proj-more" aria-controls="apa-proj-gallery" aria-expanded="false">Show all {media_count} {"photos and video" if v else "photos"}</button></p>' if media_count > 5 else ''}
</div></section>
<section class="apa-svc apa-svc-soft"><div class="apa-svc-wrap apa-svc-split">
<div class="apa-proj-story">{story}{video}</div>
<aside class="apa-svc-note"><p class="apa-label">Similar job?</p><h2>Get it checked</h2><p>Tell us about your building and we'll arrange a site survey anywhere in {AREAS_TEXT}.</p>
<div class="apa-proj-note-actions"><button type="button" class="btn btn-cta rounded fw-bold">Request a site survey</button><a class="apa-svc-wa" href="{wa}">WhatsApp {SITE["phone_display"]}</a></div></aside>
</div></section>
{faq}
<section class="apa-svc"><div class="apa-svc-wrap"><div class="apa-svc-head apa-svc-head-left"><p class="apa-label">More projects</p><h2>Related work</h2></div>
<div class="apa-card-grid apa-proj-grid">{"".join(project_card(o) for o in related)}</div>
<p class="apa-svc-more-link"><a href="https://{HOST}/projects/">See all projects</a></p></div></section>
</main>"""


def list_hero(crumb, title, lead, feature):
    """Left-aligned page hero with a featured project photo on the right (same layout as the service pages)."""
    full, small, alt = proj_photos(feature)[0]
    return f"""<section class="apa-svc apa-svc-hero apa-list-hero"><div class="apa-svc-wrap apa-svc-hero-grid">
<div class="apa-svc-hero-text">
<nav class="apa-svc-crumbs" aria-label="Breadcrumb"><a href="https://{HOST}/">Home</a><span aria-hidden="true"> / </span><span>{esc(crumb)}</span></nav>
<p class="apa-label">Our work</p>
<h1>{esc(title)}</h1>
<p class="apa-svc-lead">{esc(lead)}</p>
<div class="apa-svc-actions"><button type="button" class="btn btn-cta rounded fw-bold">Request a site survey</button><a class="apa-svc-wa" href="{WA}">WhatsApp {SITE["phone_display"]}</a></div>
<p class="apa-svc-area">We work in {AREAS_TEXT}.</p>
</div>
<figure class="apa-svc-hero-img apa-list-feature"><a href="https://{HOST}/project/{feature["slug"]}/">{site_img(full, alt, eager=True, small=small, sizes="(max-width: 991px) calc(100vw - 40px), 540px")}</a>
<figcaption><span>Latest project</span><a href="https://{HOST}/project/{feature["slug"]}/">{esc(feature["name"])}</a></figcaption></figure>
</div></section>"""


# Line icons for the services (the same ones as the Services menu), plus "all" for the project filter
SVC_ICON_PATHS = {
    "all": '<rect x="4" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2"/>',
    "construction": '<rect x="3" y="6" width="18" height="13" rx="1"/><path d="M3 10.3h18M3 14.7h18M9 6v4.3M15 6v4.3M6 10.3v4.4M12 10.3v4.4M18 10.3v4.4M9 14.7V19M15 14.7V19"/>',
    "roofing-system": '<path d="M2.5 12 12 4.5 21.5 12"/><path d="M5.5 9.6 12 4.5l6.5 5.1"/><path d="M6 10.5V20h12v-9.5"/><path d="M10 20v-5h4v5"/>',
    "iron-work": '<path d="M4 20V8M20 20V8M3 20h18M4 9.5h16M8 9.5V20M12 9.5V20M16 9.5V20"/><path d="M4 8a8 4 0 0 1 16 0"/>',
    "flooring": '<path d="M12 3.5 20.5 12 12 20.5 3.5 12z"/><path d="M7.75 7.75l8.5 8.5M16.25 7.75l-8.5 8.5"/>',
    "furniture": '<path d="M6 11V8a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v3"/><path d="M3 13a2 2 0 0 1 4 0v2h10v-2a2 2 0 0 1 4 0v4H3z"/><path d="M5 17v2.5M19 17v2.5"/>',
}


def svc_icon(key):
    return (f'<svg class="apa-chip-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{SVC_ICON_PATHS[key]}</svg>')


def projects_listing():
    used = [s_ for s_ in SVC if any(s_ in p["services"] for p in PROJECTS)]
    short = {"construction": "Building", "roofing-system": "Roofing", "iron-work": "Iron work", "flooring": "Flooring", "furniture": "Furniture"}
    def chip(key, full, short_, on):
        return (f'<button type="button" class="apa-proj-chip" data-filter="{key}" aria-pressed="{"true" if on else "false"}" aria-label="{esc(full)}" title="{esc(full)}">'
                f'{svc_icon("all" if key == "*" else key)}<span class="apa-chip-label" aria-hidden="true"><span class="apa-chip-full">{esc(full)}</span>'
                f'<span class="apa-chip-short">{esc(short_)}</span></span></button>')
    chips = chip("*", "All projects", "All", True) + "".join(chip(s_, SVC[s_]["name"], short.get(s_, SVC[s_]["name"]), False) for s_ in used)
    return f"""<main id="apa-main" class="apa-svc-page apa-proj-list">
{list_hero("Projects", "Projects", "Houses, shop lots, warehouses and roofs we've built and repaired around Taiping and Perak.", PROJECTS[0])}
<section class="apa-svc apa-svc-soft apa-list-body"><div class="apa-svc-wrap">
<div class="apa-proj-filter" role="group" aria-label="Filter projects by service">{chips}</div>
<div class="apa-card-grid apa-proj-grid" id="apa-proj-grid">{"".join(project_card(p, "h2") for p in PROJECTS)}</div>
<p class="apa-proj-empty" hidden>No projects for this service yet.</p>
</div></section>
</main>"""


def gallery_listing():
    """Projects gallery page: every project's photos, grouped by project, then extra photos per service."""
    def tile(full, small, alt):
        w, h = webp_dims(small)
        return (f'<a class="apa-svc-photo apa-gal-photo" href="https://{HOST}/{full}" aria-label="Open photo: {esc(alt)}">'
                f'<img src="https://{HOST}/{small}" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>')
    groups = []
    for p in PROJECTS:
        tiles = "".join(tile(*ph) for ph in proj_photos(p))
        groups.append(f'<section class="apa-gal-group"><h2><a href="https://{HOST}/project/{p["slug"]}/">{esc(p["name"])}</a></h2>'
                      f'<p class="apa-proj-where">{PIN_SVG}<span>{esc(proj_place(p))} · {esc(proj_services(p))}</span></p>'
                      f'<div class="apa-svc-gallery">{tiles}</div></section>')
    for s_ in SERVICES:
        extra = [n for n in s_["gallery"] if not n.startswith("proj:") and upload(n)]
        if not extra:
            continue
        tiles = "".join(tile(upload(n), upload(n), f'{s_["name"]} work by APA Construction, photo {i + 1}') for i, n in enumerate(extra))
        groups.append(f'<section class="apa-gal-group"><h2><a href="https://{HOST}/{s_["slug"]}/">More {esc(s_["name"].lower())} work</a></h2>'
                      f'<div class="apa-svc-gallery">{tiles}</div></section>')
    return f"""<main id="apa-main" class="apa-svc-page apa-gal-page">
{list_hero("Gallery", "Photo gallery", "Photos from our own jobs. Tap a photo to view it full size, then use the arrow keys or swipe.", PROJECTS[0])}
<section class="apa-svc apa-svc-soft apa-list-body"><div class="apa-svc-wrap">
{"".join(groups)}
</div></section>
</main>"""


def home_projects():
    return f'<div class="apa-card-grid apa-proj-grid apa-home-projects">{"".join(project_card(p) for p in PROJECTS[:3])}</div>'


def with_cta(t):
    """Add the 'Next steps' call-to-action section (copied from the articles page) above the footer."""
    src = (SITE_SRC / "pages" / "articles" / "index.html").read_text()
    cta = re.search(r'<section id="section-249-27".*?(?=<section id="section-8-10")', src, re.S).group(0)
    assert '<section id="section-8-10"' in t
    return t.replace('<section id="section-8-10"', cta + '<section id="section-8-10"', 1)


def build_articles():
    d = SRC / "articles"
    arts = [read_article(f) for f in sorted(d.glob("*.md")) if not f.name.startswith("_")] if d.exists() else []
    arts = sorted((a for a in arts if a.get("draft", "false") != "true"), key=lambda a: (a.get("date", ""), a.get("featured", "false") == "true"), reverse=True)
    taken = set()
    for a in arts:                      # two articles with the same address: the older one gets -2, -3, ...
        base, n = a["slug"], 2
        while a["slug"] in taken:
            a["slug"] = f"{base}-{n}"
            n += 1
        taken.add(a["slug"])
    pages = {}
    for a in arts:
        path = f"articles/{a['slug']}/"
        date = a.get("date", TODAY)
        words = len(re.findall(r"\w+", a["body"]))
        h2s = [h for h in re.findall(r"^## (.+)$", a["body"], re.M) if h.strip().lower() != "sources"]
        toc = "".join(f'<li><a href="#{re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")}">{esc(h)}</a></li>' for h in h2s)
        pretty = dt.date.fromisoformat(date).strftime("%-d %b %Y")
        content = md_to_html(a["body"])
        first = re.match(r"\s*<p>(.*?)</p>(.*)", content, re.S)
        lead, rest = (first.group(1), first.group(2)) if first else ("", content)
        aside = (f'<aside class="apa-toc-aside"><nav class="apa-toc" aria-label="On this page"><p class="apa-toc-title">On this page</p><ol>{toc}</ol></nav></aside>'
                 if len(h2s) >= 4 else "")
        body = (f'<div class="apa-article-layout{" has-toc" if aside else ""}"><div class="apa-article"><p class="apa-article-meta"><time datetime="{date}">{pretty}</time>'
                f'<span aria-hidden="true"> · </span>{max(1, round(words / 200))} min</p>'
                + (f'<figure class="apa-figure apa-article-cover"><img src="https://{HOST}{a["cover"]}" alt="{esc(a.get("cover_alt", ""))}" width="1200" height="750" fetchpriority="high" decoding="async"></figure>' if a.get("cover") else "")
                + (f'<p class="apa-lead">{lead}</p>' if lead else "") + rest + "</div>" + aside + "</div>")
        pages[path] = with_cta(policy_page(a["title"], body, crumb=f'<a href="https://{HOST}/articles/">Articles</a><span class="separator"> / </span>{esc(a["title"])}'))
        meta(path, f"{a['title']} | APA Construction", a.get("description", ""),
             md_doc(a["title"], a.get("description", ""), path, f"Published: {date} by APA Construction, Taiping\n\n{a['body']}\n\n{CTA_MD}"),
             HOME + [("articles/", "Articles"), (path, a["title"])], lastmod=date,
             image=(abs_url(a["cover"].lstrip("/")) if a.get("cover") else None),
             extra=[{"@type": "BlogPosting", "headline": a["title"], "description": a.get("description", ""), "datePublished": date,
                     "dateModified": a.get("updated", date), "author": {"@id": BIZ_ID}, "publisher": {"@id": BIZ_ID},
                     "mainEntityOfPage": abs_url(path), "inLanguage": "en-MY", "keywords": a.get("tags", "")}])
    idx = (SITE_SRC / "pages" / "articles" / "index.html").read_text()
    def cover(a):
        m = re.search(r"!\[([^\]]*)\]\((/img/[^)]+)\)", a["body"])
        if a.get("cover"):
            return a["cover"], a["title"]
        if not m:
            return None, ""
        src = m.group(2)
        found = upload(Path(src).stem) if not (SRC / "static" / src.lstrip("/")).is_file() else None
        return (f"https://{HOST}/{found}" if found else f"https://{HOST}{src}"), m.group(1)

    def topic(a):
        t = a["title"].lower()
        for words, name in ((("termite",), "Termites"), (("cabinet",), "Kitchens"), (("roof", "awning", "porch"), "Roofing"), (("extension", "pre-war", "kampung"), "Construction"),
                            (("floor",), "Flooring"), (("grille", "gate"), "Iron work"), (("termite",), "Termites"), (("paint",), "Painting"),
                            (("contractor",), "Hiring a contractor"), (("permit",), "Permits"), (("cost", "price"), "Costs")):
            if any(w in t for w in words):
                return name
        return "Renovation"

    def card(a, featured=False):
        img, alt = cover(a)
        words = len(re.findall(r"\w+", a["body"]))
        when = dt.date.fromisoformat(a["date"]).strftime("%-d %b %Y") if a.get("date") else ""
        pic = (f'<div class="apa-card-img"><img src="{img}" alt="" loading="{"eager" if featured else "lazy"}" decoding="async"></div>' if img else "")
        return (f'<article class="apa-card{" apa-card-featured" if featured else ""}">{pic}<div class="apa-card-body">'
                f'<p class="apa-card-meta"><span class="apa-card-topic">{topic(a)}</span>'
                f'<time datetime="{esc(a.get("date", ""))}">{when}</time><span aria-hidden="true">·</span>{max(1, round(words / 200))} min</p>'
                f'<h2><a class="apa-card-link" href="https://{HOST}/articles/{a["slug"]}/">{esc(a["title"])}</a></h2>'
                f'<p class="apa-card-desc">{esc(a.get("description", ""))}</p>'
                f'<p class="apa-card-more" aria-hidden="true">Read the guide</p></div></article>')

    if arts:
        rest = "".join(card(a) for a in arts[1:])
        listing = (f'<h1 id="headline-66-204" class="b-headline mb-3">Renovation and roofing guides</h1>'
                   f'<p class="apa-article-intro">Practical notes for homeowners in Taiping, Perak and Penang, written by the APA Construction team.</p>'
                   f'<div class="apa-cards">{card(arts[0], featured=True)}{f"<div class=apa-card-grid>{rest}</div>" if rest else ""}</div>'
                   f'<p class="apa-cards-help">Have a question about your own house? <a href="{WA}">WhatsApp us on {SITE["phone_display"]}</a> and we will answer it.</p>')
        md_body = "\n".join(f"- [{a['title']}]({abs_url('articles/' + a['slug'] + '/')}) ({a.get('date', '')}): {a.get('description', '')}" for a in arts)
    else:
        listing = (f'<h1 id="headline-66-204" class="b-headline mb-3">Renovation and roofing guides</h1>'
                   f'<p class="apa-article-intro">No articles yet. For advice on your own house, <a href="{WA}">WhatsApp us on {SITE["phone_display"]}</a>.</p>')
        md_body = "No articles yet."
    idx = re.sub(r'<h1 id="headline-66-204"[^>]*>.*?</h1>\s*<img\s+id="image-68-204"[^>]*/?>', lambda _: listing, idx, count=1, flags=re.S)
    if "no post at the moment" in idx:
        raise SystemExit("articles index: could not replace the empty state")
    pages["articles/"] = idx
    meta("articles/", "Renovation & Roofing Guides for Perak | APA Construction",
         "Plain guides for Perak and Penang homeowners: renovation costs in RM, roof leaks, permits, flooring, kitchen cabinets and choosing a contractor.",
         md_doc("Articles — APA Construction", "Renovation tips and guides.", "articles/", md_body), HOME + [("articles/", "Articles")], page_type="CollectionPage")
    return arts, pages


# ---------- site files ----------
_ASSET_V = {}


def asset_version(name):
    """Short content hash, so a cached old page never mixes with new styles or scripts."""
    if name not in _ASSET_V:
        import hashlib
        f = DIST / name if (DIST / name).is_file() else SRC / "static" / name
        _ASSET_V[name] = hashlib.sha1(f.read_bytes()).hexdigest()[:8]
    return _ASSET_V[name]


def write(rel, text):
    if rel.endswith(".html"):
        for name in ("site.css", "apa.js"):
            text = re.sub(rf'((?:href|src)="(?:[^"]*/)?{re.escape(name)})"', lambda m: f'{m.group(1)}?v={asset_version(name)}"', text)
    p = DIST / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def build_extras(arts):
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + "".join(f"<url><loc>{abs_url(p)}</loc><lastmod>{m.get('lastmod', TODAY)}</lastmod></url>" for p, m in META.items()) + "</urlset>\n")
    if NOINDEX:
        robots = "# Preview build: not for indexing\nUser-agent: *\nDisallow: /\n"
    else:
        bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
                "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "CCBot", "meta-externalagent", "DuckAssistBot"]
        robots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {abs_url('sitemap.xml')}\n"
    write("robots.txt", robots)

    def link(p, t, d):
        return f"- [{t}]({abs_url(p + 'index.md')}): {d}"
    write("llms.txt", f"""# {SITE['name']}

> {SITE['description']}

Key facts:
- Business: {SITE['legal_name']}, a construction and home renovation contractor (general contractor)
- Based in: {ADDRESS_LINE}
- Areas served: {AREAS_TEXT}
- Services: {', '.join(s['name'] for s in SERVICES)} (roofing is our main specialty)
- Contact: WhatsApp/phone {SITE['phone_display']} ({WA}), email {SITE['email']}
- How to get a quote: message on WhatsApp with the service needed and the site address; a site survey is arranged before quoting.

Each page below is also available as HTML at the same URL without `index.md`.

## Services
{chr(10).join(link(s['slug'] + '/', s['name'], s['lead']) for s in SERVICES)}

## Company
{link('', 'Home', 'Overview, services, projects, testimonials and FAQ')}
{link('company/', 'About the company', 'Vision, mission and what to expect')}
{link('contact-us/', 'Contact', 'Phone, WhatsApp, email, address and how to request a quote')}
{link('testimonials/', 'Testimonials', 'Client reviews from Taiping and Kamunting')}

## Projects
{link('projects/', 'All projects', 'Completed case studies')}
{chr(10).join(link('project/' + p['slug'] + '/', p['name'], p['summary']) for p in PROJECTS)}
{chr(10).join(link('articles/' + a['slug'] + '/', a['title'], a.get('description', '')) for a in arts)}

## Optional
{link('projects-gallery/', 'Gallery', 'Photos of completed work')}
{link('articles/', 'Articles', 'Renovation tips and guides')}
{link('privacy-policy/', 'Privacy Policy', 'How personal data is handled')}
{link('terms-and-conditions/', 'Terms and Conditions', 'Website terms')}
- [Full site text in one file]({abs_url('llms-full.txt')})
""")
    full = "\n\n---\n\n".join(m["md"] for p, m in META.items() if m.get("md") and not p.startswith(("privacy", "terms")))
    write("llms-full.txt", f"# {SITE['name']} — full site content\n\nGenerated {TODAY}. Source: {abs_url()}\n\n---\n\n{full}")
    write(".nojekyll", "")
    write("humans.txt", f"/* TEAM */\nCompany: {SITE['name']}\nLocation: Taiping, Perak, Malaysia\nContact: {SITE['email']}\n\n/* SITE */\nStatic site, built with build.py. Last update: {TODAY}\n")
    if os.environ.get("CNAME"):
        write("CNAME", os.environ["CNAME"] + "\n")


def build_404(missing):
    nf = policy_page("Page not found", f'<p>That page has moved or never existed.</p><p><a href="https://{HOST}/">Go to the home page</a> or '
                     f'<a href="{WA}">WhatsApp us on {SITE["phone_display"]}</a>.</p>', crumb="Page not found")
    nf = transform(nf, "", dict(title="Page not found | APA Construction", desc="This page does not exist.", crumbs=HOME), missing)
    # 404.html is served for any missing path, so links must be absolute from the site root.
    nf = re.sub(r'\b(href|src|data-original-src)=(["\'])(?!https?:|mailto:|tel:|#|/|data:)([^"\']*)\2', lambda m: f'{m.group(1)}={m.group(2)}{BASE}{m.group(3)}{m.group(2)}', nf)
    nf = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ", ".join(
        (BASE + p.strip() if not p.strip().startswith(("http", "/")) else p.strip()) for p in m.group(1).split(",")) + '"', nf)
    nf = re.sub(r"url\((['\"]?)(?!https?:|/|data:)([^)'\"]+)\1\)", lambda m: f"url({m.group(1)}{BASE}{m.group(2)}{m.group(1)})", nf)
    nf = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex">', nf)
    nf = re.sub(r'<link rel="alternate" type="text/markdown"[^>]*>\n?', "", nf)
    write("404.html", nf)


def build_css():
    """One style sheet for every page, in cascade order: the base layout, our design layer, then the
    old per-page blocks (they used to sit in each page after our layer, so they still come last)."""
    parts = [SRC / "static" / "css" / "legacy.css", SRC / "static" / "apa-modern.css", SRC / "static" / "css" / "blocks.css"]
    css = "\n".join(f.read_text() for f in parts)
    # light minify: drop comments and extra spaces (never around ":", "+" or "-", which can matter)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css).replace(";}", "}")
    (DIST / "site.css").write_text(css.strip() + "\n")
    shutil.rmtree(DIST / "css")
    (DIST / "apa-modern.css").unlink()


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SITE_SRC / "files", DIST)
    shutil.copytree(SRC / "static", DIST, dirs_exist_ok=True)
    build_css()
    # projects: drafts only on the preview site (NOINDEX), never on the live site
    PROJECTS[:] = [_clean_project(p) for p in PROJECTS if NOINDEX or not p.get("draft")]
    define_pages()
    arts, art_pages = build_articles()
    raw = {}
    for f in (SITE_SRC / "pages").rglob("index.html"):
        key = f.parent.relative_to(SITE_SRC / "pages").as_posix()
        raw["" if key == "." else key + "/"] = f.read_text()
    raw.update(art_pages)
    # project pages: the shared service-page shell with the project layout inside
    shell = raw["construction/"]
    a, b = shell.find('<section id="section-46-90"'), shell.find('<section id="section-249-27"')
    if a < 0 or b < a:
        raise SystemExit("project pages: could not find the service page content markers")
    for p in PROJECTS:
        raw[f"project/{p['slug']}/"] = shell[:a] + project_main(p) + shell[b:]
    # Projects page: the new listing replaces the old intro and filter list
    t = raw["projects/"]
    a1, a2 = t.find('<section id="section-2-143"'), t.find("<div id='inner_content-82-143'")
    b1, b2 = t.find('<section id="section-2-13"'), t.find('<section id="section-249-27"')
    if min(a1, a2, b1, b2) < 0:
        raise SystemExit("projects page: could not find the content markers")
    raw["projects/"] = t[:a1] + projects_listing() + t[a2:b1] + t[b2:]
    # Gallery page: every project photo, grouped by project
    t = raw["projects-gallery/"]
    a1, a2 = t.find('<section id="section-2-143"'), t.find("<div id='inner_content-82-143'")
    b1, b2 = t.find('<section id="section-2-13"'), t.find('<section id="section-249-27"')
    if min(a1, a2, b1, b2) < 0:
        raise SystemExit("gallery page: could not find the content markers")
    raw["projects-gallery/"] = t[:a1] + gallery_listing() + t[a2:b1] + t[b2:]
    # Home page: the three newest projects as cards
    t = raw[""]
    a, b = t.find('<div id="_dynamic_list-302-27"'), t.find('<section id="section-240-27"')
    if a < 0 or b < a:
        raise SystemExit("home page: could not find the recent projects list")
    raw[""] = t[:a] + home_projects() + "</div></section>" + t[b:]
    missing = set()
    # /project/ is an old address: send visitors to the real Projects page
    write("project/index.html", f'<!doctype html><html lang="en-MY"><meta charset="utf-8"><title>Projects | APA Construction</title>'
          f'<meta name="robots" content="noindex"><link rel="canonical" href="{abs_url("projects/")}">'
          f'<meta http-equiv="refresh" content="0;url=../projects/"><p><a href="../projects/">See our projects</a></p></html>')
    for key, h in sorted(raw.items()):
        if key.rstrip("/") in SVC:  # service pages: replace the old main content with the new layout
            a, b = h.find('<section id="section-46-90"'), h.find('<section id="section-249-27"')
            if a < 0 or b < a:
                raise SystemExit(f"{key}: could not find the service page content markers")
            h = h[:a] + service_main(SVC[key.rstrip("/")]) + h[b:]
        m = META.get(key)
        if m is None:  # pages without their own entry: keep, but out of search
            m = dict(title="Projects | APA Construction", desc="Projects archive.", crumbs=HOME)
        out = transform(h, key, m, missing)
        if key not in META:
            out = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex">', out)
            out = re.sub(r'<link rel="alternate" type="text/markdown"[^>]*>\n?', "", out)
        write(key + "index.html", out)
        if m.get("md"):
            write(key + "index.md", m["md"])
    build_404(missing)
    build_extras(arts)
    if missing:
        print("WARNING: not copied locally (still pointing at the old site):")
        for u in sorted(missing):
            print("  ", u)
    print(f"Built {len(raw)} pages into {DIST} (NOINDEX={NOINDEX})")


if __name__ == "__main__":
    main()
