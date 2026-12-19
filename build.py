#!/usr/bin/env python3
"""Builds the static site in public/ from the design files in design/.

Run:  python3 build.py
"""
import html, json, os, re, shutil, datetime

import theme

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
SITE = "https://thepunitshah.com"
TODAY = datetime.date.today().isoformat()
IMG = json.load(open(os.path.join(ROOT, "src/images.json")))
_SITE = json.load(open(os.path.join(ROOT, "src/site.json")))
CONTACT = _SITE["contact_email"]
GA_ID = _SITE.get("ga_measurement_id", "")
FORM_KEY = _SITE["web3forms_access_key"]
GA_TAG = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
          f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA_ID}')</script>") if GA_ID else ""
CRAWLERS = json.load(open(os.path.join(ROOT, "src/crawlers.json")))

PAGES = {
    "Main": dict(path="/", nav=None,
        title="Punit Shah | East Africa's Four-Star Hotel Maverick",
        desc="Punit Shah is the founder and CEO of K Hotels, the number one hotel in Entebbe, Uganda. Hotelier, entrepreneur and board advisor across the Gulf and East Africa."),
    "About": dict(path="/about/", nav="About",
        title="About Punit Shah | Hotelier, Entrepreneur, Board Member",
        desc="The story of Punit Shah: founder of K Hotels Entebbe, operator of eight businesses across Uganda and the UAE, and a board member by design."),
    "Ventures": dict(path="/ventures/", nav="Ventures",
        title="Ventures | K Hotels Entebbe and Seven More Businesses | Punit Shah",
        desc="K Hotels Entebbe, Emiboozi, Yuti Breweriies, City One Tourism and Travel, By Kurators, LumiLife, Rudra Agro and White Rose: the businesses Punit Shah has built."),
    "Board": dict(path="/board-advisory/", nav="Board and Advisory",
        title="Board and Advisory Roles in Hospitality | Punit Shah",
        desc="Punit Shah takes non-executive director and advisory board roles in hospitality, travel and consumer businesses across the Gulf and East Africa."),
    "Mentorship": dict(path="/mentorship/", nav="Mentorship",
        title="Mentorship for Founders in East Africa and the Gulf | Punit Shah",
        desc="One to one mentorship with Punit Shah for founders in hospitality, travel, food and beverage, and consumer brands in East Africa and the Gulf."),
    "Series": dict(path="/series/", nav="Series",
        title="Building Beyond Borders | Video Series by Punit Shah",
        desc="Short, honest videos from Punit Shah on running a hotel and building companies across Uganda and the UAE."),
    "Insights": dict(path="/insights/", nav="Insights",
        title="Insights on Four-Star Hotels in East Africa | Punit Shah",
        desc="Lessons from Punit Shah on four-star hotels in East Africa, leading people, and building across the UAE and Uganda."),
    "Press": dict(path="/press/", nav="Press",
        title="Press Kit and Speaking | Punit Shah",
        desc="Bio, fact sheet, awards, press coverage, photos and speaking topics for Punit Shah, founder and CEO of K Hotels Entebbe."),
    "Contact": dict(path="/contact/", nav="Contact",
        title="Contact Punit Shah | Board, Hospitality, Mentorship and Media",
        desc="Contact Punit Shah about board and advisory roles, hotel and hospitality partnerships in East Africa, mentorship, or media and speaking."),
}
ORDER = ["About", "Ventures", "Board", "Mentorship", "Series", "Insights", "Press", "Contact"]

BLOBS = {
    "ba3abd313846d30a106ea6ebdf9ea9b9": "punit-shah-portrait",
    "74c6d5b81fec94a946b98fb526c039b2": "punit-shah-hotelier",
    "ae3983d5cc8d001094289b8a55bf5204": "k-hotels-rooftop-pool",
    "b397414c9c7e1b5e9416d6ebd7279e78": "k-hotels-rooftop-terrace",
    "3e0c54d8d653b3356aba56e16ad42c77": "k-hotels-entebbe-exterior",
    "c025f28ee64f8b5e2788e2dd501b2635": "k-hotels-lake-suite",
    "dc92922817ab315b9e7847d847352be7": "k-hotels-team",
}
REMOTE = {
    "Awards/image00010.png": "award-east-africa-brand-quality",
    "Awards/20250523_152556%20copy.png": "award-gulf-achievers-2024",
    "Awards/image00011.png": "award-peoples-choice-2022",
    "Awards/20250523_152618%2011.png": "award-international-business-summit-2022",
    "images/Next%20Media%20Uganda%20Visit.jpg": "next-media-uganda-visit",
    "images/Big%20FM%20feature%20for%20City%20One.jpg": "big-fm-city-one",
    "images/Repatriation%20charter%20permissions.jpg": "repatriation-charters-2020",
}
SOCIAL = [
    ("LinkedIn", "https://www.linkedin.com/in/thepunitshah/"),
    ("Instagram", "https://www.instagram.com/thepunitshah/"),
    ("YouTube", "https://www.youtube.com/@thepunitshah"),
    ("TikTok", "https://www.tiktok.com/@thepunitshah"),
    ("Facebook", "https://www.facebook.com/thepunitshah"),
    ("X", "https://x.com/TheShahPunit"),
    ("Threads", "https://www.threads.com/@thepunitshah"),
]
VENTURES = {
    "K Hotels": ("logo-k-hotels", "https://khotels.ug/"),
    "Emiboozi": ("logo-emiboozi", "http://emiboozibyk.com"),
    "Yuti Breweriies": ("logo-yuti-breweriies", "https://www.ybl.ug/"),
    "City One Tourism": ("logo-city-one", "https://www.cityonetours.com/"),
    "City One Tourism and Travel": ("logo-city-one", "https://www.cityonetours.com/"),
    "By Kurators": ("logo-by-kurators", "https://bykurators.com/"),
    "LumiLife": ("logo-lumilife", "http://lumilife.ae"),
    "Rudra Agro": ("logo-rudra-agro", "https://www.rudraagro.com"),
    "White Rose": ("logo-white-rose", "https://www.whiterose.com"),
    "White Rose General Trading": ("logo-white-rose", "https://www.whiterose.com"),
    "White Rose General Trading LLC": ("logo-white-rose", "https://www.whiterose.com"),
}
REELS = json.load(open(os.path.join(ROOT, "src/reels.json")))
SIZES = theme.SIZES


def normalise(style):
    """Snap the design's many text sizes onto one type scale."""
    def size(m):
        v = int(m.group(1))
        return "font-size:%dpx" % next(t for lim, t in SIZES if v <= lim)

    def lh(m):
        v = float(m.group(1))
        return "line-height:%s" % ("1" if v <= 1.05 else "1.08" if v <= 1.12 else "1.2" if v <= 1.3 else "1.6")
    style = re.sub(r"font-size:(\d+)px", size, style)
    return re.sub(r"line-height:([\d.]+)(?![\d.]*px)", lh, style)


def logo(name):
    key, _ = VENTURES[name]
    w, h, _ = IMG[key]
    return f'<img class="logo" src="/images/{key}.webp" width="{w}" height="{h}" alt="{name} logo" loading="lazy" decoding="async">'


HOME_VIDEOS = [
    ("hH07GIoHx1c", "The real challenges of building in two countries"),
    ("mbK_YUZWMe8", "Our best employee left for a competitor"),
    ("LRIl0Kg2i8E", "From construction worker to hotel manager"),
]
BOARD_FAQ = [
    ("What board roles does Punit Shah take?",
     "Non-executive director seats, advisory board seats and fixed-term advisory projects, in hospitality, travel and consumer businesses across the Gulf and East Africa."),
    ("What board experience does Punit Shah have?",
     "He is a current board member of Yuti Breweriies in Uganda and a past board member of LumiLife in Dubai. He is the founder and CEO of K Hotels in Entebbe."),
    ("Why appoint an operator from East Africa to a board?",
     "Punit has operated in the UAE and Uganda at the same time for more than a decade. He brings first-hand experience of licensing, currency, supply chain, hiring and service standards in both markets."),
]

VENTURES_FAQ = [
    ("Which businesses does Punit Shah run?",
     "Eight, across Uganda and the UAE: K Hotels, Emiboozi, Yuti Breweriies, City One Tourism and Travel, By Kurators, LumiLife, Rudra Agro and White Rose General Trading."),
    ("What is K Hotels Entebbe?",
     "A four-star hotel with 48 rooms and suites in Entebbe, Uganda. It opened in 2018 and reached an operating profit within nine months. It is ranked number one of 65 hotels in Entebbe on Tripadvisor and was named in Tripadvisor's Top 25 Hotels in Africa in 2022 and 2023."),
    ("Why did Punit build a four-star hotel and not a five-star one?",
     "Most visitors to Uganda travel for business or family, not for a luxury holiday. A well-run four-star hotel fits what they can spend every week of the year, and 48 rooms can be filled and run to standard every day."),
    ("What is Emiboozi?",
     "A restobar in Entebbe, ranked number one of 76 places to eat in the town on Tripadvisor. Punit started it because guests loved the service at K Hotels and wanted the same care at a price they could come back to often."),
    ("What does Yuti Breweriies make?",
     "Yuti Breweriies makes Torrero liqueur in Uganda. Torrero won the People's Choice Quality Award in 2021 and 2022 and was a Platinum winner at the East Africa Brand Quality Awards 2024/25. Punit sits on its board."),
    ("Which business came first?",
     "City One Tourism and Travel, started in Dubai in 2012. In 2020 it organised repatriation flights when borders closed."),
    ("How many people do the businesses employ?",
     "About 600 people directly, plus more than 150 jobs with the vendors who serve them. In Uganda one earner supports about four people, so the businesses support more than 3,000 people."),
    ("How do I reach one of the businesses?",
     'Each business on this page links to its own website. For partnerships, supply or investment conversations, write to Punit through the <a href="/contact/" style="border-bottom:1px solid">contact page</a>.'),
]

BASE_CSS = """
@font-face{font-family:'Inter';font-style:normal;font-weight:400 600;font-display:swap;src:url(/fonts/inter-latin-wght-normal.woff2) format('woff2')}
@font-face{font-family:'Cormorant Garamond';font-style:normal;font-weight:500;font-display:swap;src:url(/fonts/cormorant-garamond-latin-500-normal.woff2) format('woff2')}
@font-face{font-family:'Cormorant Garamond';font-style:normal;font-weight:600;font-display:swap;src:url(/fonts/cormorant-garamond-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Cormorant Garamond';font-style:italic;font-weight:500;font-display:swap;src:url(/fonts/cormorant-garamond-latin-500-italic.woff2) format('woff2')}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:#F6F1E7;color:#14201B;font-size:16px;line-height:1.6;font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}a:hover{color:#B08A4E}
:focus-visible{outline:2px solid #B08A4E;outline-offset:3px}
img{max-width:100%;height:auto}
h1,h2,h3{text-wrap:balance}
.skip{position:absolute;left:-999px;top:0;background:#14201B;color:#F6F1E7;padding:12px 18px;z-index:9}.skip:focus{left:8px;top:8px}
.wrap{max-width:1440px;margin:0 auto;display:flex;flex-direction:column}
.hd{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;padding:24px 72px;border-bottom:1px solid #D9CFBC}
.brand{font-family:'Cormorant Garamond',Georgia,serif;font-size:28px;font-weight:600;letter-spacing:.02em}
.nav{display:flex;flex-wrap:wrap;gap:8px 26px;font-size:14px;letter-spacing:.04em}
.nav a{padding:6px 0;border-bottom:1px solid transparent}.nav a[aria-current]{border-bottom-color:#B08A4E}
.ft{padding:40px 72px;display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;font-size:13px;color:#4A564F;border-top:1px solid #D9CFBC}
.ft nav{display:flex;flex-wrap:wrap;gap:10px 22px}
video.clip{width:100%;height:auto;aspect-ratio:9/16;object-fit:cover;display:block;background:#14201B}
.vid{display:flex;flex-direction:column;gap:10px;color:#14201B}
.vid img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:#E4DAC4}
.vid small{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#6B5B35}
.vid b{font-family:'Cormorant Garamond',Georgia,serif;font-size:24px;font-weight:600;line-height:1.2}
input,select,textarea{font-family:inherit;font-size:16px;padding:14px;border:1px solid #B9AE96;background:#FBF8F1;color:#14201B;width:100%}
label{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#4A564F}
button{font-family:inherit}
.hp{position:absolute;left:-9999px}
.logo{height:72px;width:auto;max-width:min(190px,100%);object-fit:contain;align-self:flex-start;margin-bottom:12px;display:block}
.go{display:inline-block;margin-top:14px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;border-bottom:1px solid currentColor;padding-bottom:3px;align-self:flex-start}
.reel{position:relative;display:block;aspect-ratio:9/16;overflow:hidden;background:#14201B;color:#fff}.reel:hover{color:#fff}
.reel img{width:100%;height:100%;object-fit:cover;display:block}
.reel span{position:absolute;left:0;right:0;bottom:0;padding:56px 14px 14px;background:linear-gradient(transparent,rgba(10,16,13,.92) 55%);display:flex;flex-direction:column;gap:6px}
.reel small{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#E4DAC4}
.reel b{font-family:'Cormorant Garamond',Georgia,serif;font-size:20px;font-weight:600;line-height:1.2}
@media(max-width:820px){.hd{padding:16px 20px}.ft{padding:32px 20px}.nav{gap:4px 16px;font-size:13px}.brand{font-size:24px}}
"""

BASE_CSS = theme.CSS
ARTICLES = theme.load_articles(open(os.path.join(ROOT, "src/articles.md"), encoding="utf-8").read())


def mobile_rule(style):
    """Derive a phone override for one desktop style string."""
    out = []
    for decl in style.split(";"):
        if ":" not in decl:
            continue
        prop, val = [x.strip() for x in decl.split(":", 1)]
        if prop == "grid-template-columns":
            m = re.match(r"repeat\((\d)", val)
            if m:
                n = int(m.group(1))
                out.append("grid-template-columns:" + ("repeat(2,minmax(0,1fr))" if n >= 4 else "minmax(0,1fr)"))
            elif "200px" in val:
                out.append("grid-template-columns:minmax(0,1fr)")
        elif prop in ("padding", "gap", "margin"):
            def shrink(m):
                v = int(m.group(1))
                if prop == "gap":
                    return f"{28 if v >= 48 else v}px"
                return f"{20 if v == 72 else 56 if v >= 88 else 28 if v >= 56 else 24 if v >= 40 else v}px"
            new = re.sub(r"(\d+)px", shrink, val)
            if new != val:
                out.append(f"{prop}:{new}")
        elif prop == "font-size":
            m = re.match(r"(\d+)px", val)
            if m and int(m.group(1)) >= 28:
                v = int(m.group(1))
                out.append(f"font-size:{max(24, round(v * 0.5 + 6))}px")
        elif prop in ("height", "min-height"):
            m = re.match(r"(\d+)px", val)
            if m and int(m.group(1)) >= 400:
                out.append(f"{prop}:340px")
    if "border-bottom:1px solid #D9CFBC" in style and re.search(r"padding:28px (28px 28px 0|0 28px 28px)", style):
        out.append("padding:24px 0")
    return ";".join(out)


def picture(name, alt, style, eager=False):
    w, h, sw = IMG[name]
    attrs = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    if not os.path.exists(os.path.join(ROOT, "src/images", name + "-700.webp")):
        return f'<img src="/images/{name}.webp" width="{w}" height="{h}" alt="{alt}" {attrs} style="{style}">'
    return (f'<img src="/images/{name}.webp" srcset="/images/{name}-700.webp {sw}w, /images/{name}.webp {w}w" '
            f'sizes="(max-width:820px) 100vw, 50vw" width="{w}" height="{h}" alt="{alt}" {attrs} style="{style}">')


def video_card(vid, label, title):
    return (f'<a class="vid" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">'
            f'<img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" width="320" height="180" alt="" loading="lazy" decoding="async">'
            f'<small>{label}</small><b>{title}</b></a>')


NAV = [("About", "About", "/about/"), ("Ventures", "Ventures", "/ventures/"), ("Board", "Board and Advisory", "/board-advisory/"),
       ("Insights", "Insights", "/insights/"), ("Press", "Press", "/press/"), ("Contact", "Contact", "/contact/")]
NAV_PARENT = {"Mentorship": "Board", "Series": "Insights"}


def header(cur):
    cur = NAV_PARENT.get(cur, cur)
    links = "".join(
        f'<a href="{p}"' + (' class="cta"' if k == "Contact" else "") + (' aria-current="page"' if k == cur else "") + f'>{label}</a>'
        for k, label, p in NAV)
    return (f'<header class="hd"><a class="brand" href="/"><img src="/images/ps-logo.webp" width="57" height="38" alt="PS monogram">Punit Shah</a>'
            f'<input class="mt" type="checkbox" id="mt" aria-label="Open menu"><label class="mb" for="mt">Menu</label>'
            f'<nav class="nav" aria-label="Main">{links}</nav></header>')


def footer():
    soc = "".join(f'<a href="{u}" target="_blank" rel="me noopener">{n}</a>' for n, u in SOCIAL)
    return (f'<footer class="ft"><div><img src="/images/ps-logo.webp" width="66" height="44" alt="" loading="lazy">Punit Shah. Hotelier and entrepreneur, Dubai and Uganda.<br>'
            f'<a href="mailto:{CONTACT}">{CONTACT}</a><br>© {TODAY[:4]} Punit Shah.</div>'
            f'<nav aria-label="More pages"><a href="/mentorship/">Mentorship</a><a href="/series/">Video series</a><a href="/insights/#articles">Articles</a><a href="/privacy/">Privacy</a>{soc}</nav></footer>')


PERSON = {
    "@type": "Person", "@id": SITE + "/#punit", "name": "Punit Shah", "url": SITE + "/",
    "image": SITE + "/images/punit-shah-hotelier.webp",
    "jobTitle": "Founder and CEO, K Hotels",
    "alternateName": ["Punit Hiten Shah", "ThePunitShah"],
    "disambiguatingDescription": "Dubai-based founder and CEO of K Hotels Entebbe, Uganda. Not the United States hotelier of the same name.",
    "description": "Dubai-based hotelier and entrepreneur. Founder and CEO of K Hotels, the number one hotel in Entebbe, Uganda on TripAdvisor. Operates eight businesses across Uganda and the UAE and takes board and advisory roles in hospitality, travel and consumer businesses.",
    "email": CONTACT,
    "homeLocation": {"@type": "City", "name": "Dubai, United Arab Emirates"},
    "worksFor": {"@id": SITE + "/#khotels"},
    "knowsAbout": ["Four-star hotels", "Hospitality in East Africa", "Hotel development in Uganda", "Board governance",
                   "Market entry into the Gulf and East Africa", "Travel and tourism", "Founder mentorship"],
    "sameAs": [u for _, u in SOCIAL],
}
HOTEL = {
    "@type": "Hotel", "@id": SITE + "/#khotels", "name": "K Hotels Entebbe", "url": "https://khotels.ug/",
    "image": SITE + "/images/k-hotels-rooftop-pool.webp",
    "address": {"@type": "PostalAddress", "streetAddress": "Plot 32, Hill Road", "addressLocality": "Entebbe", "addressCountry": "UG"},
    "numberOfRooms": 48, "starRating": {"@type": "Rating", "ratingValue": "4"},
    "founder": {"@id": SITE + "/#punit"},
    "award": ["Tripadvisor Travellers' Choice Best of the Best, Top 25 Hotels in Africa, 2022 (#25)",
              "Tripadvisor Travellers' Choice Best of the Best, Top 25 Hotels in Africa, 2023 (#14)"],
}


def faq_ld(pairs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


HEAD_LINKS = ('<meta name="theme-color" content="#0B2340"><meta name="msvalidate.01" content="A11E037A5CC9019F76D6A7948B0F8235">'
              '<link rel="preload" href="/fonts/besley-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
              '<link rel="preload" href="/fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
              '<link rel="icon" href="/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">')


def build_article(a):
    e = html.escape
    url = f"{SITE}/insights/{a['slug']}/"
    title = a["title"] if len(a["title"]) > 48 else f"{a['title']} | Punit Shah"
    img = f"{SITE}/images/{a['image'] or 'og'}.{'webp' if a['image'] else 'jpg'}"
    graph = [PERSON, {"@type": "BlogPosting", "@id": url + "#article", "headline": a["title"], "description": a["dek"],
                      "datePublished": a["date"], "dateModified": a["date"], "author": {"@id": SITE + "/#punit"},
                      "publisher": {"@id": SITE + "/#punit"}, "image": img, "mainEntityOfPage": url, "inLanguage": "en", "sameAs": a["link"]},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                 {"@type": "ListItem", "position": 2, "name": "Insights", "item": SITE + "/insights/"},
                 {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, separators=(",", ":"), ensure_ascii=False)
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><meta name="description" content="{e(a["dek"])}"><link rel="canonical" href="{url}">'
            '<meta name="author" content="Punit Shah"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
            + HEAD_LINKS +
            f'<meta property="og:type" content="article"><meta property="og:site_name" content="Punit Shah"><meta property="og:title" content="{e(a["title"])}">'
            f'<meta property="og:description" content="{e(a["dek"])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}">'
            f'<meta property="article:published_time" content="{a["date"]}"><meta name="twitter:card" content="summary_large_image">'
            f'<style>{BASE_CSS.replace(chr(10), "")}</style><script type="application/ld+json">{ld}</script>{GA_TAG}</head>'
            '<body><a class="skip" href="#main">Skip to content</a><div class="wrap">' + header("Insights") + theme.article_body(a, picture) + footer() + "</div></body></html>")
    d = os.path.join(OUT, "insights", a["slug"])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)


def build_page(key):
    meta = PAGES[key]
    src = open(os.path.join(ROOT, "design", key + ".dc.html"), encoding="utf-8").read()
    body = src[src.index("</helmet>") + 9: src.index("</x-dc>")].strip()
    # drop the design wrapper, header and footer; the build supplies shared ones
    body = body[body.index(">") + 1: body.rindex("</div>")]
    nav_end = body.index("</nav>") + 6
    body = body[re.search(r"</(header|div)>", body[nav_end:]).end() + nav_end:]
    fm = max(body.rfind("<footer"), body.rfind('<div style="padding:40px 72px;display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;font-size:13px'))
    body = body[:fm].strip()

    # links
    for k, m in PAGES.items():
        body = body.replace(f'href="{k}.dc.html"', f'href="{m["path"]}"')
    # images
    first = [True]

    def img_sub(m):
        tag = m.group(0)
        srcu = re.search(r'src="([^"]+)"', tag).group(1)
        alt = re.search(r'alt="([^"]*)"', tag).group(1)
        style = re.search(r'style="([^"]*)"', tag).group(1)
        name = None
        if srcu.startswith("/_blob/"):
            name = BLOBS[srcu[7:]]
        else:
            for r, n in REMOTE.items():
                if srcu.endswith(r):
                    name = n
        if not name:
            return ""  # trophy photos still live on the old site; shown as text until originals arrive
        eager = first[0] and key in ("Main", "About", "Ventures")
        first[0] = False
        return picture(name, alt, style, eager)
    body = re.sub(r"<img\b[^>]*>", img_sub, body)
    body = re.sub(r'<div style="background:#EBE2CE;aspect-ratio:1/1[^"]*"></div>', "", body)
    # video cards with real thumbnails
    body = re.sub(
        r'<a href="https://www\.youtube\.com/watch\?v=([\w-]{11})" target="_blank" rel="noopener" style="aspect-ratio:16/10;[^"]*"><span[^>]*>([^<]*)</span><span[^>]*>([^<]*)</span></a>',
        lambda m: video_card(m.group(1), m.group(2), m.group(3)), body)
    # Instagram reels with their cover image
    def reel(m):
        name = REELS[m.group(1)]
        w, h, _ = IMG[name]
        return (f'<a class="reel" href="https://www.instagram.com/reel/{m.group(1)}/" target="_blank" rel="noopener">'
                f'<img src="/images/{name}.webp" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
                f'<span><small>{m.group(2)}</small><b>{m.group(3)}</b></span></a>')
    body = re.sub(
        r'<a href="https://www\.instagram\.com/reel/([\w-]+)/" target="_blank" rel="noopener" style="aspect-ratio:9/14;[^"]*"><span[^>]*>([^<]*)</span><span[^>]*>([^<]*)</span></a>',
        reel, body)
    # venture cards: logo plus a link to the business website
    def home_card(m):
        name = m.group(3)
        if name not in VENTURES:
            return m.group(0)
        return (f'<a href="{VENTURES[name][1]}" target="_blank" rel="noopener" style="{m.group(1)};color:inherit">{logo(name)}'
                f'<div style="{m.group(2)}">{name}</div>{m.group(4)}<span class="go">Visit website</span></a>')
    body = re.sub(r'<div style="(background:#F6F1E7;padding:28px;[^"]*)"><div style="([^"]*)">([^<]+)</div>(<div[^>]*>[^<]*</div>)</div>', home_card, body)

    def venture_card(m):
        name = html.unescape(m.group(3)).strip()
        if name not in VENTURES:
            return m.group(0)
        return (f'{m.group(1)}{logo(name)}{m.group(2)}{m.group(3)}{m.group(4)}'
                f'<a class="go" href="{VENTURES[name][1]}" target="_blank" rel="noopener">Visit website</a>{m.group(5)}')
    body = re.sub(r'(<article style="background:#EBE2CE;padding:32px">)(<h3[^>]*>)([^<]+)(</h3>.*?)(</article>)', venture_card, body, flags=re.S)
    if key == "Main":
        body = re.sub(r"<!-- HERO -->.*?<!-- PROOF STRIP -->", lambda m: theme.hero(picture), body, flags=re.S)
        # a wide hotel photo under the proof strip, and a photo on each of the three cards
        band = ('<figure style="margin:0;position:relative">' +
                picture("k-hotels-rooftop-pool", "Rooftop infinity pool at K Hotels Entebbe at dusk",
                        "width:100%;height:520px;object-fit:cover;object-position:50% 60%;display:block").replace('sizes="(max-width:820px) 100vw, 50vw"', 'sizes="100vw"') +
                '<figcaption style="position:absolute;left:0;right:0;bottom:0;padding:0 72px 28px;color:#F6F1E7;font-size:13px;letter-spacing:0.22em;text-transform:uppercase;text-shadow:0 1px 8px rgba(0,0,0,.6)">K Hotels, Entebbe. Rooftop at dusk.</figcaption></figure>')
        body = body.replace("<!-- WHAT I DO -->", band, 1)
        cards = {"Hotels": ("k-hotels-entebbe-exterior", "K Hotels Entebbe building exterior"),
                 "Boards": ("punit-shah-hotelier", "Punit Shah, hotelier and board member"),
                 "Beyond hotels": ("k-hotels-team", "The K Hotels team on the rooftop")}
        for title, (img, alt) in cards.items():
            marker = re.search(r'<div style="border-top:2px solid #B08A4E;padding-top:24px;[^"]*">(?=<div[^>]*>' + title + "</div>)", body)
            assert marker, title
            pic = picture(img, alt, "width:100%;aspect-ratio:4/3;height:auto;object-fit:cover;display:block;margin-bottom:8px").replace("50vw", "33vw")
            body = body[:marker.end()] + pic + body[marker.end():]
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    hv = iter(HOME_VIDEOS)

    def home_vid(m):
        v = next(hv)
        return video_card(v[0], "Watch on YouTube", v[1])
    body = re.sub(r'<div style="aspect-ratio:9/16;[^"]*">Reel: [^<]*</div>', home_vid, body)
    body = body.replace("background:repeating-linear-gradient(135deg,#E4DAC4 0 14px,#EBE2CE 14px 28px)", "background:#EFE7D6")
    body = body.replace("background:repeating-linear-gradient(135deg,#E4DAC4 0 14px,#F1EADA 14px 28px)", "background:#EFE7D6")
    # page specific fixes
    extra_ld = []
    if key == "Press":
        body = re.sub(r'<a href="/press/"([^>]*)>Copy bio</a>',
                      r'<button type="button" id="copybio"\1>Copy bio</button>', body)
        body = body.replace('id="copybio" style="', 'id="copybio" style="background:none;border:0;cursor:pointer;color:inherit;padding:0 0 4px;')
        body = re.sub(r'<a href="/press/"[^>]*>Download press kit \(PDF\)</a>', "", body)
        body += ('<script>document.getElementById("copybio").addEventListener("click",function(){'
                 'var t=this.previousElementSibling.textContent;navigator.clipboard&&navigator.clipboard.writeText(t);this.textContent="Copied"})</script>')
    if key == "Contact":
        body = body.replace("[5] working days", "5 working days")
        body = body.replace('<form style="', '<form id="contact-form" method="POST" action="https://api.web3forms.com/submit" style="')
        body = body.replace('<div style="display:flex;flex-direction:column;gap:8px"><label for="name">',
                            '<input type="hidden" name="access_key" value="' + FORM_KEY + '"><input type="hidden" name="subject" value="New enquiry from thepunitshah.com"><input type="hidden" name="from_name" value="thepunitshah.com"><input type="hidden" name="redirect" value="https://thepunitshah.com/thanks/"><p class="hp"><label>Leave empty <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label></p><p id="form-msg" role="alert" style="margin:0;color:#8A2B1D" hidden></p>'
                            '<div style="display:flex;flex-direction:column;gap:8px"><label for="name">', 1)
        body = body.replace('<input id="name" type="text">', '<input id="name" name="name" type="text" autocomplete="name" required>')
        body = body.replace('<input id="email" type="email">', '<input id="email" name="email" type="email" autocomplete="email" required>')
        body = body.replace('<input id="company" type="text">', '<input id="company" name="company" type="text" autocomplete="organization">')
        body = body.replace('<select id="topic">', '<select id="topic" name="topic">')
        body = body.replace('<textarea id="message" rows="6">', '<textarea id="message" name="message" rows="6" required>')
        body += ('<script>(function(){var f=document.getElementById("contact-form");if(!f||!window.fetch)return;var m=document.getElementById("form-msg"),b=f.querySelector("button[type=submit]");'
                 'f.addEventListener("submit",function(e){e.preventDefault();b.disabled=true;b.textContent="Sending";m.hidden=true;'
                 'fetch(f.action,{method:"POST",headers:{Accept:"application/json"},body:new FormData(f)}).then(function(r){return r.json()}).then(function(d){'
                 'if(d.success){if(window.gtag)gtag("event","generate_lead",{form:"contact"});location.href="/thanks/"}else{throw 0}}).catch(function(){'
                 'b.disabled=false;b.textContent="Send message";m.textContent="Sorry, that did not send. Please email ' + CONTACT + ' instead.";m.hidden=false})})})()</script>')
    if key == "Board":
        cta = body.rfind('<div style="background:#14201B')
        faq = ('<section aria-labelledby="bfaq" style="padding:96px 72px;display:flex;flex-wrap:wrap;gap:56px">'
               '<h2 id="bfaq" style="flex:1 1 300px;margin:0;font-family:\'Cormorant Garamond\',serif;font-weight:500;font-size:44px;line-height:1.05">Questions boards ask</h2>'
               '<div style="flex:2 1 560px;min-width:0;border-top:1px solid #14201B">' +
               "".join(f'<div style="padding:28px 0;border-bottom:1px solid #D9CFBC"><h3 style="margin:0 0 10px;font-family:\'Cormorant Garamond\',serif;font-size:28px;font-weight:600">{q}</h3>'
                       f'<p style="margin:0;line-height:1.65;color:#2E3B35">{a}</p></div>' for q, a in BOARD_FAQ) +
               "</div></section>")
        body = body[:cta] + faq + body[cta:]
        extra_ld.append(faq_ld(BOARD_FAQ))
    if key == "Main":
        sec = re.search(r'<section aria-labelledby="faq".*?</section>', body, re.S)
        if sec:
            pairs = re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", sec.group(0), re.S)
            extra_ld.append(faq_ld([(strip_tags(q), strip_tags(a)) for q, a in pairs]))
    if key == "Ventures":
        extra_ld.append(HOTEL)
        vfaq = ('<section aria-labelledby="vfaq" style="padding:96px 72px;display:flex;flex-wrap:wrap;gap:56px">'
                '<h2 id="vfaq" style="flex:1 1 300px;margin:0;font-family:\'Cormorant Garamond\',serif;font-weight:500;font-size:44px;line-height:1.05">Questions about the businesses</h2>'
                '<div style="flex:2 1 560px;min-width:0;border-top:1px solid #14201B">' +
                "".join(f'<div style="padding:28px 0;border-bottom:1px solid #D9CFBC"><h3 style="margin:0 0 10px;font-family:\'Cormorant Garamond\',serif;font-size:28px;font-weight:600">{q}</h3>'
                        f'<p style="margin:0;line-height:1.65;color:#2E3B35">{a}</p></div>' for q, a in VENTURES_FAQ) +
                "</div></section>")
        end = body.rfind("</main>")
        body = (body[:end] + vfaq + body[end:]) if end >= 0 else body + vfaq
        extra_ld.append(faq_ld([(q, strip_tags(a)) for q, a in VENTURES_FAQ]))
    if key == "Press":
        def clip(n, cap):
            return (f'<figure style="margin:0;display:flex;flex-direction:column;gap:8px"><video class="clip" muted loop playsinline preload="none" poster="/images/{n}.webp" width="720" height="1280" aria-label="{cap}">'
                    f'<source src="/video/{n}.mp4" type="video/mp4"></video><figcaption style="font-size:12px;color:#6B5B35">{cap}</figcaption></figure>')
        stage = ('<section aria-labelledby="stage" style="padding:0 72px 88px;display:flex;flex-wrap:wrap;gap:56px">'
                 '<div style="flex:1 1 300px;display:flex;flex-direction:column;gap:16px"><h2 id="stage" style="margin:0;font-family:\'Cormorant Garamond\',serif;font-weight:500;font-size:44px;line-height:1.05">On stage</h2>'
                 '<p style="margin:0;line-height:1.65;color:#2E3B35">Punit speaks to founders, hotel teams and business groups in Dubai and Uganda. To book him, use the contact page.</p></div>'
                 '<div style="flex:2 1 560px;min-width:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;max-width:640px">'
                 + clip("speaking-room", "Punit Shah speaking to a business group") + clip("speaking-panel", "Punit Shah on a studio panel") + '</div></section>')
        at = body.find('<section style="background:#EBE2CE;padding:88px 72px;display:flex;flex-direction:column;gap:32px">')
        assert at > 0
        body = body[:at] + stage + body[at:]
        body += ('<script>if("IntersectionObserver" in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){'
                 'if(e.isIntersecting){e.target.play().catch(function(){})}else{e.target.pause()}})},{threshold:.4});'
                 'document.querySelectorAll("video.clip").forEach(function(v){io.observe(v)})}</script>')
    body = theme.extras(key, body, picture)
    if key == "Insights":
        body = theme.after_section(body, 1, theme.posts_section(ARTICLES, picture, "Articles"))
    if key == "Main":
        at = body.index('<section aria-labelledby="insights"')
        body = body[:at] + theme.posts_section(ARTICLES[:3], picture, "Latest articles", more=True) + body[at:]
    body = theme.retheme(body)
    if "<main" not in body:
        body = f'<main id="main">{body}</main>'
    else:
        body = body.replace("<main", '<main id="main"', 1)
    body = body.replace("'Cormorant Garamond',serif", "'Cormorant Garamond',Georgia,serif")

    # inline styles -> classes, with phone overrides
    classes = {}

    def cls(m):
        st = normalise(m.group(1).strip().rstrip(";"))
        if st not in classes:
            classes[st] = f"c{len(classes) + 1}"
        return f'class="{classes[st]}"'
    body = re.sub(r'(?<=\s)style="([^"]*)"', cls, body)
    css = "".join(f".{c}{{{s}}}" for s, c in classes.items())
    mob = "".join(f".{c}{{{r}}}" for s, c in classes.items() for r in [mobile_rule(s)] if r)
    css = BASE_CSS.replace("\n", "") + css + f"@media(max-width:820px){{{mob}}}"

    url = SITE + meta["path"]
    page_type = "ProfilePage" if key in ("Main", "About") else "ContactPage" if key == "Contact" else "WebPage"
    webpage = {"@type": page_type, "@id": url + "#page", "url": url, "name": meta["title"], "description": meta["desc"],
               "isPartOf": {"@id": SITE + "/#site"}, "about": {"@id": SITE + "/#punit"}, "dateModified": TODAY}
    if key in ("Main", "About"):
        webpage["mainEntity"] = {"@id": SITE + "/#punit"}
    graph = [
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Punit Shah", "publisher": {"@id": SITE + "/#punit"}, "inLanguage": "en"},
        PERSON, webpage,
    ]
    if key != "Main":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": meta["nav"], "item": url}]})
    if key != "Ventures":
        graph.append({"@type": "Hotel", "@id": SITE + "/#khotels", "name": "K Hotels Entebbe", "url": "https://khotels.ug/"})
    graph += extra_ld
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, separators=(",", ":"), ensure_ascii=False)
    e = html.escape
    og_type = "profile" if key in ("Main", "About") else "website"
    head = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(meta["title"])}</title><meta name="description" content="{e(meta["desc"])}">'
        f'<link rel="canonical" href="{url}"><meta name="author" content="Punit Shah">'
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
        + HEAD_LINKS +
        f'<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Punit Shah">'
        f'<meta property="og:title" content="{e(meta["title"])}"><meta property="og:description" content="{e(meta["desc"])}">'
        f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/images/og.jpg">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@TheShahPunit">'
        f'<style>{css}</style><script type="application/ld+json">{ld}</script>{GA_TAG}</head>'
    )
    page = (head + '<body><a class="skip" href="#main">Skip to content</a><div class="wrap">' +
            header(key) + body + footer() + "</div></body></html>")
    d = os.path.join(OUT, meta["path"].strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)
    return len(page.encode())


def simple_page(path, title, h1, text):
    css = BASE_CSS.replace("\n", "")
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><meta name="robots" content="noindex">' +
            HEAD_LINKS + f'<style>{css}</style></head><body><div class="wrap">' + header(None) +
            f'<main id="main" style="padding:96px 20px;text-align:center;max-width:760px;margin:0 auto"><h1 style="font-family:\'Besley\',Georgia,serif;font-weight:500;font-size:44px;letter-spacing:-.02em;margin:0 0 16px">{h1}</h1>'
            f'<p style="font-size:18px;line-height:1.6">{text}</p></main>' + footer() + "</div></body></html>")
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(page)


def write(name, text):
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(text)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "src/images"), os.path.join(OUT, "images"))
    shutil.copytree(os.path.join(ROOT, "src/fonts"), os.path.join(OUT, "fonts"))
    shutil.copytree(os.path.join(ROOT, "src/video"), os.path.join(OUT, "video"))
    for k in PAGES:
        print(f"{PAGES[k]['path']:20} {build_page(k) / 1024:.0f} KB")
    simple_page("404.html", "Page not found | Punit Shah", "This page has moved",
                'The site was rebuilt in December 2026 and this address no longer exists. Try '
                '<a href="/" style="border-bottom:1px solid">Home</a>, <a href="/about/" style="border-bottom:1px solid">About</a>, '
                '<a href="/ventures/" style="border-bottom:1px solid">Ventures</a>, <a href="/insights/" style="border-bottom:1px solid">Insights</a> or '
                '<a href="/contact/" style="border-bottom:1px solid">Contact</a>.')
    simple_page("privacy/index.html", "Privacy | Punit Shah", "Privacy",
                'This site is run by Punit Shah. If you use the contact form, your name, email, company and message are sent to me by email through Web3Forms, '
                'and I use them only to reply to you. The site uses Google Analytics to count visits and see which pages are read; it sets cookies to do that. '
                'I do not sell or share your details. To ask what I hold about you, or to have it deleted, write to '
                f'<a href="mailto:{CONTACT}" style="border-bottom:1px solid">{CONTACT}</a>.')
    os.makedirs(os.path.join(OUT, "signature"), exist_ok=True)
    shutil.copy(os.path.join(ROOT, "src/signature.html"), os.path.join(OUT, "signature", "index.html"))
    write("_redirects", "".join(f"/{a} {b} 301\n" for a, b in [
        ("about.html", "/about/"), ("ventures.html", "/ventures/"), ("series.html", "/series/"), ("insights.html", "/insights/"),
        ("passions.html", "/about/"), ("community.html", "/about/"), ("nature.html", "/about/"), ("images.html", "/press/"),
        ("media.html", "/press/"), ("contact.html", "/contact/"), ("board.html", "/board-advisory/"), ("mentorship.html", "/mentorship/"),
        ("press.html", "/press/"), ("blog", "/insights/"), ("blog/*", "/insights/"), ("feed", "/insights/"), ("home", "/")]))
    simple_page("thanks/index.html", "Thank you | Punit Shah", "Thank you.", "Your message has been sent. I reply within 5 working days.")
    for a in ARTICLES:
        build_article(a)
    shutil.copy(os.path.join(ROOT, "src/favicon.png"), OUT)
    shutil.copy(os.path.join(ROOT, "src/apple-touch-icon.png"), OUT)
    write("favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#14201B"/><text x="32" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="30" font-weight="600" fill="#C9A35E">PS</text></svg>')
    write("robots.txt", "User-agent: *\nAllow: /\nDisallow: /thanks/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in CRAWLERS) + f"Sitemap: {SITE}/sitemap.xml\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"<url><loc>{SITE}{m['path']}</loc><lastmod>{TODAY}</lastmod></url>\n" for m in PAGES.values()) +
          "".join(f"<url><loc>{SITE}/insights/{a['slug']}/</loc><lastmod>{a['date']}</lastmod></url>\n" for a in ARTICLES) + "</urlset>\n")
    write("_headers", "https://:project.pages.dev/*\n  X-Robots-Tag: noindex\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n"
          "/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/images/*\n  Cache-Control: public, max-age=2592000\n/video/*\n  Cache-Control: public, max-age=2592000\n")
    write("llms.txt", open(os.path.join(ROOT, "src/llms.txt"), encoding="utf-8").read() + "\n## Articles\n\n" +
          "".join(f"- [{a['title']}]({SITE}/insights/{a['slug']}/): {a['dek']}\n" for a in ARTICLES))


if __name__ == "__main__":
    main()
