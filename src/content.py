"""All site content lives here. Edit text here, then run `python3 build.py`.

Every page is a list of blocks. The same blocks render to HTML (for people)
and to Markdown (for AI crawlers and llms.txt), so the two never drift apart.
"""

SITE = {
    "name": "APA Construction",
    "legal_name": "APA Construction PLT",
    "tagline": "Construction & Renovation Contractor in Taiping, Perak & Penang",
    "description": (
        "APA Construction is a construction and renovation contractor based in Taiping, Perak. "
        "We build and renovate houses, shop lots, offices and factories in Taiping, Kamunting, the rest of Perak and Penang: "
        "building work, roofing, iron work, flooring and built-in furniture."
    ),
    "phone_display": "011-1876 7708",
    "phone_e164": "+601118767708",
    "whatsapp": "601118767708",
    "email": "angpa89@gmail.com",
    "street": "10, Lorong Kilang 3B, Kawasan Perindustrian Ringan Tupai",
    "postcode": "34000",
    "city": "Taiping",
    "state": "Perak",
    "country": "MY",
    "maps_url": "https://www.google.com/maps/search/?api=1&query=APA+Construction+10+Lorong+Kilang+3B+Kawasan+Perindustrian+Ringan+Tupai+34000+Taiping+Perak",
    "facebook": "https://www.facebook.com/people/APA-Construction/100057103637801/",
    "areas": ["Taiping", "Kamunting", "Perak", "Penang"],
    "founded_note": "In business since 2015 (6+ years of in-house iron work experience as of 2021).",
}

SERVICES = [
    {
        "slug": "construction",
        "seo_title": 'Construction Contractor in Taiping, Perak | APA Construction',
        "seo_desc": 'Builder in Taiping, Perak: new houses, extensions, shop lots and factory buildings, from footings and slabs to the roof. Book a site survey on WhatsApp.',
        "name": "Construction",
        "lead": "We build new houses, extensions, shop lots and factory buildings, from the plans to the finish.",
        "card": "plastering",
        "know": "Most mid-size and large builds take at least 3 to 5 weeks, depending on the job. Book a site survey and we'll give you a plan and a price.",
        "overview": [
            "We take on whole builds: new houses, extensions, shop lots, offices and factory buildings.",
            "Before work starts, we look at the site and agree the cost and the plan with you. During the build, we check each stage against that plan. When the job is done, we go through it with you to make sure it is what we agreed.",
        ],
        "list_intro": "Whole buildings, or one part of the job on its own:",
        "items": ["New Houses", "House Extensions", "Shop Lots & Commercial Units", "Factory & Warehouse Buildings", "Foundations: Footings & Ground Beams", "Concrete Floor Slabs", "Site Clearing & Levelling", "House Renovation", "Brick Wall & Plastering", "Painting", "Electrical Wiring", "Plumbing"],
        "gallery": ["proj:orange-feature-house-renovation/09", "proj:warehouse-slab-steel-frame/01", "proj:roof-extension-truss-rebuild/01", "proj:warehouse-slab-steel-frame/04", "proj:taman-sri-kota-shop-unit/10"],
    },
    {
        "slug": "roofing-system",
        "seo_title": 'Roofing Contractor Taiping: Re-roof & Leak Repair | APA Construction',
        "seo_desc": 'Re-roofing, roof leak repair, insulation and waterproofing in Taiping and Perak. Certified BMI RoofPro installer for Monier tiles. Book a roof inspection.',
        "name": "Roofing System",
        "badge": "Certified BMI RoofPro installer (BMI makes Monier roof tiles) since January 2022",
        "lead": "Roofs built for Perak's sun and heavy rain.",
        "card": "roofing-system-img",
        "know": "The right roof keeps the rain out and the heat down. With good insulation, the rooms under it stay cool even on hot afternoons.",
        "overview": [
            "A roof job has two parts. First, the design: we work out what the roof has to do (keep out heavy rain, cut the heat, carry the tiles) and choose the system to match.",
            "Second, the follow-up: after the roof is on, we show you what to check, so if a problem starts we can fix it early.",
        ],
        "list_intro": "We design, install and repair roofs: tiles, metal deck, insulation and waterproofing.",
        "items": ["Roof Replacement & Re-roofing", "Roof Leak Inspection & Repair", "Truss System", "Roof Insulation System", "Roof Tiles", "Metal Deck Roofing", "Awning Roofing", "Flat Slab Waterproofing"],
        "gallery": ["proj:monier-perspective-reroof/02", "proj:taiping-shop-lot-roof-replacement/01", "proj:shop-lot-metal-deck-reroof/01", "roofing-system-case-7", "proj:lightweight-truss-monier-tiles/03"],
    },
    {
        "slug": "iron-work",
        "seo_title": 'Iron Work Taiping: Gates, Grilles & Car Porches | APA Construction',
        "seo_desc": 'Made-to-measure main gates, window and door grilles, fences and car porch frames, built in our Taiping workshop for homes across Perak and Penang.',
        "name": "Iron Work",
        "lead": "Each gate is made to measure for your house, from the first sketch to installation.",
        "card": "iron-work-img",
        "know": "Pick a simple design for grilles and gates. Plain lines trap less dust, and because iron work outlasts almost everything else in a renovation, a simple style won't look dated.",
        "overview": [
            "We have over 6 years of in-house iron work experience, from simple window grilles to full front gates.",
            "We design each piece with you and make it in our own workshop. Our gates are built for the weather and need little upkeep.",
        ],
        "list_intro": "We design and make gates, grilles and steel frames to fit your house.",
        "items": ["Window Grilles", "Door Grilles", "Main Gate", "Stainless Steel Gate", "Fences", "Car Porch Steel Frames"],
        "gallery": ["iron-work-gallery-img-4", "proj:orange-feature-house-renovation/10", "main-gate-kamunting-1", "proj:roof-extension-truss-rebuild/03", "iron-work-gallery-img-2"],
    },
    {
        "slug": "flooring",
        "seo_title": 'Flooring Contractor in Taiping, Perak | APA Construction',
        "seo_desc": 'Floor and wall tiles, mosaic, HDF laminate and concrete floors in Taiping and Perak. We level the base first so your new floor lies flat and lasts.',
        "name": "Flooring",
        "lead": "We lay floors on time and at the price we agreed.",
        "card": "flooring-img",
        "know": "Two things drive flooring cost: the type of floor and the state of the surface under it. An uneven base is the most common problem, and levelling it adds to the price.",
        "overview": [
            "The floor takes more wear than anything else in a house, so we help you pick one that suits how you use each room and your budget.",
            "We prepare the base first, because most floor problems start with an uneven or damp surface underneath.",
        ],
        "list_intro": "We prepare the base, lay the floor and finish the edges.",
        "items": ["Floor Tiles & Mosaic", "Wall Tiles", "HDF Laminated Floor", "Concrete Floor", "Floor Levelling & Screeding"],
        "gallery": ["proj:orange-feature-house-renovation/03", "flooring-gallery-img-1", "proj:orange-feature-house-renovation/04", "flooring-gallery-img-2", "proj:taman-sri-kota-shop-unit/05"],
    },
    {
        "slug": "furniture",
        "seo_title": 'Built-in Kitchen Cabinets & Furniture, Taiping | APA Construction',
        "seo_desc": 'Built-in kitchen cabinets and furniture in Taiping, Perak, designed with you and made to measure for your space. See our Kamunting kitchen project.',
        "name": "Furniture",
        "lead": "Built-in furniture and kitchen cabinets, designed with you and made to measure.",
        "card": "furniture-img",
        "know": "Measure the space you really have before you choose. Many owners order furniture they saw on social media, then find it doesn't suit how they live, and it becomes the most expensive mistake in the renovation.",
        "overview": [
            "Shop-bought furniture rarely fits a Malaysian kitchen or bedroom exactly, so we design and build ours to measure.",
            "We draw each piece with you, from one built-in cabinet to a full kitchen, and make it to fit the space you have.",
        ],
        "list_intro": "Every house is different, so we design each piece with you. We make:",
        "items": ["Custom Built-in Furniture", "Kitchen Cabinet"],
        "gallery": ["furniture-apa-construction-4", "kitchen-kamunting-2", "furniture-gallery-img-3", "furniture-gallery-img-4", "furniture-gallery-img-5"],
    },
]

# Projects: one JSON file per project in src/projects/ (edited in Pages CMS). Newest "date" first.
def _load_projects():
    import json
    from pathlib import Path
    out = []
    for f in sorted((Path(__file__).parent / "projects").glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except ValueError as e:
            print(f"WARNING: skipped {f.name}: not valid JSON ({e})")
            continue
        if not isinstance(d, dict) or not str(d.get("name") or "").strip():
            print(f"WARNING: skipped {f.name}: it has no project name")
            continue
        d["slug"] = f.stem
        out.append(d)
    return sorted(out, key=lambda d: (str(d.get("date") or ""), d["slug"]), reverse=True)


PROJECTS = _load_projects()

TESTIMONIALS = [
    {"name": "Chuah Sun Chin", "place": "Assam Kumbang", "img": "chuah-sun-chin",
     "text": "Ang is truly an expert of construction works especially roofing. My home was always hot during afternoon for the last few decades, and we took his advice to implement Monier insulation system and turns out my home has never been so chilling as before."},
    {"name": "JJ Ooi", "place": "Pokok Assam", "img": "ooi-jong-joo",
     "text": "It was an urgent renovation job and I hardly found any contractors who were willing to commit to the short timeline, APA had showed outstanding commitment to the job, and managed to complete the job nicely and on time. Kudos to Ang and his team."},
    {"name": "Ng Joo Kee", "place": "Kg Boyan", "img": "ng-joo-kee",
     "text": "It was years ago I approached Ang for construction work, to build a house from ground up, 7 years later everything still sturdy, no crack on wall, nothing wrong with pipe and so on, extremely high-quality work and worth it."},
    {"name": "Richard Suey", "place": "Kamunting", "img": "richard-suey",
     "text": "I am an interior designer myself and very picky over the small details in house renovation, I appointed APA for my home renovation based on my design. Eventually, APA managed to keep up with my design of more than 90% which is extremely impressive."},
]

EXPECT = [
    ("We keep our word", "We agree the timeline and the cost with you, then stick to them. If something changes on site, we tell you before we carry on."),
    ("Careful workmanship", "Our own skilled team does the work, and we take care over the corners and edges that are easy to rush."),
    ("Materials we trust", "We choose the materials ourselves, such as Monier roof tiles and Sika waterproofing, and we tell you why we picked them."),
]

STEPS = [
    ("Tell us about your project.", "Start by letting us know what you're looking for."),
    ("We'll get back to you.", "We read every message and get back to you to ask for any details we need."),
    ("Schedule your project.", "Once we agree on the plan and the price, we start work and keep you updated at each stage."),
]

COMPANY = {
    "about": "APA Construction is a construction and renovation contractor based in Taiping, Perak. We build new houses, shop lots, offices and factories, and we renovate and repair existing ones. Our work covers the structure and the finish: foundations, extensions and roofs, then iron gates and grilles, floors, and built-in kitchens and furniture. We agree the plan and the price with you before work starts, and we check each stage as the job goes.",
    "vision": "To be the contractor people in Perak call first, for a new building or a renovation.",
    "mission": "Do careful work, keep our word on time and cost, and treat every client's building as if it were our own.",
}

# Facts restated as Q&A, using only facts stated elsewhere on the site.
FAQ = [
    ("Where does APA Construction work?",
     "APA Construction is based in Taiping, Perak. We take construction and renovation jobs mainly in Taiping and Kamunting, across the whole of Perak, and in Penang."),
    ("What services does APA Construction offer?",
     "Construction and renovation of houses, shop lots, offices and factories: new buildings, extensions, foundations, concrete slabs, brick walls and plastering, painting, electrical wiring and plumbing; roofing (roof replacement, leak repair, truss, insulation, roof tiles, metal deck, awnings and flat slab waterproofing); iron work (window and door grilles, main gates, stainless steel gates, fences and car porch frames); flooring (floor and wall tiles, mosaic, HDF laminate, concrete floors and floor levelling); and custom built-in furniture and kitchen cabinets. APA Construction is a certified BMI RoofPro installer."),
    ("How long does a construction project take?",
     "Most mid-size and large builds take at least 3 to 5 weeks, depending on the job. A roof replacement on a typical house takes about 5 to 7 days. We start with a site survey, then give you a plan and a price."),
    ("How do I get a quote?",
     "WhatsApp or call 011-1876 7708, or send the contact form on this site. Tell us what you need and where the site is; we will reply and arrange a site survey."),
]

# Short versions of the reviews (exact words, trimmed with "…") for the service pages.
SHORT_QUOTES = {
    "Chuah Sun Chin": "Ang is truly an expert of construction works especially roofing. … My home has never been so chilling as before.",
    "JJ Ooi": "APA had showed outstanding commitment to the job, and managed to complete the job nicely and on time.",
    "Ng Joo Kee": "7 years later everything still sturdy, no crack on wall, nothing wrong with pipe … extremely high-quality work and worth it.",
    "Richard Suey": "I am an interior designer myself and very picky … APA managed to keep up with my design of more than 90% which is extremely impressive.",
}

# Main photo at the top of each service page (path under the site root). Defaults to the first gallery photo.
SERVICE_HERO = {
    "roofing-system": "proj:bmi-roofpro-monier-roof/01",
}

# Short overview text for the service pages (same facts as "overview", fewer words).
# Service page overview text (the same as each service's "overview").
OVERVIEW_SHORT = {s["slug"]: s["overview"] for s in SERVICES}
