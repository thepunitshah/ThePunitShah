"""Look and feel: palette, type, shared sections, and the articles section.

The palette and the display face come from the PS monogram: navy outline, gold fill,
Clarendon-style letters. Type follows the K Hotels brand: Montserrat for headings and interface, Aleo for body text.
"""
import html
import re

NAVY, GOLD, DEEP_GOLD, PAPER, STONE, LINE, BODY, MUTED, ON_DARK = (
    "#0B2340", "#D4B06E", "#75581F", "#FAF9F6", "#EEEAE1", "#DCD6C8", "#3D4756", "#5C6676", "#C9D1DC")
DISPLAY = "'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif"

# old design colour -> new
COLOURS = {
    "#F6F1E7": PAPER, "#14201B": NAVY, "#EBE2CE": STONE, "#D9CFBC": LINE, "#B08A4E": GOLD, "#C9A35E": GOLD,
    "#8A6B2F": DEEP_GOLD, "#6B5B35": DEEP_GOLD, "#2E3B35": BODY, "#4A564F": MUTED, "#CFC8B6": ON_DARK,
    "#E4DAC4": "#E4DFD3", "#EFE7D6": STONE, "#B9AE96": "#C5BEAE", "#FBF8F1": "#FFFFFF", "#F1EADA": STONE,
    "#2C3C34": "#22395A",
}
# display sizes: Montserrat Bold is wider and heavier than the old face, so headings come down a step
DISPLAY_SIZE = [(20, 18), (24, 18), (28, 20), (32, 24), (40, 28), (44, 34), (56, 40), (64, 48), (999, 60)]
SIZES = [(12, 12), (13, 13), (15, 14), (17, 16), (19, 18), (21, 20), (24, 24), (28, 28), (34, 34), (40, 40), (48, 48), (999, 60)]

CSS = """
@font-face{font-family:'Aleo';font-style:normal;font-weight:400 700;font-display:swap;src:url(/fonts/aleo-latin-wght-normal.woff2) format('woff2')}
@font-face{font-family:'Montserrat';font-style:normal;font-weight:700 800;font-display:swap;src:url(/fonts/montserrat-latin-wght-normal.woff2) format('woff2')}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:#FAF9F6;color:#0B2340;font-size:17px;line-height:1.6;font-family:'Aleo',Georgia,'Times New Roman',serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}a:hover{color:#75581F}
:focus-visible{outline:2px solid #D4B06E;outline-offset:3px}
img{max-width:100%;height:auto}
h1,h2,h3{text-wrap:balance}p{text-wrap:pretty}
.skip{position:absolute;left:-999px;top:0;background:#0B2340;color:#fff;padding:12px 18px;z-index:9}.skip:focus{left:8px;top:8px}
.wrap{max-width:1440px;margin:0 auto;display:flex;flex-direction:column;background:#FAF9F6}
.hd{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between;padding:22px 72px;background:#FAF9F6;color:#0B2340}
.mt{position:absolute;opacity:0;width:1px;height:1px}.mb{display:none;cursor:pointer;color:#0B2340;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;letter-spacing:0;font-weight:600;font-size:15px;padding:9px 16px;box-shadow:inset 0 0 0 1.5px #0B2340;border-radius:999px}
.mt:focus-visible+.mb{outline:2px solid #D4B06E;outline-offset:3px}
.brand{display:flex;align-items:center;gap:14px;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-size:21px;font-weight:700;letter-spacing:-.01em;color:#0B2340;font-weight:600}
.brand:hover{color:#0B2340}.brand img{height:38px;width:auto;display:block}
.nav{display:flex;flex-wrap:wrap;align-items:center;gap:4px 30px;font-size:14px;font-weight:500;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif}
.nav a.cta{color:#0B2340;background:none;padding:10px 20px;border:1.5px solid #0B2340;border-radius:999px;font-weight:600}.nav a.cta:hover{background:#0B2340;color:#fff}
.nav a{padding:6px 0;color:#3D4756;border-bottom:2px solid transparent}.nav a:hover{color:#0B2340}.nav a[aria-current]{color:#0B2340;border-bottom-color:#D4B06E}
.ft{padding:56px 72px;display:flex;flex-wrap:wrap;gap:28px 56px;justify-content:space-between;align-items:flex-start;font-size:15px;background:#0B2340;color:#C9D1DC}
.ft img{height:44px;width:auto;display:block;margin-bottom:16px}.ft a:hover{color:#D4B06E}
.ft nav{display:flex;flex-wrap:wrap;gap:10px 24px;max-width:520px}
.hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);align-items:end;background:#FAF9F6;color:#0B2340;padding:24px 72px 0;gap:64px}
.hero-t{padding:40px 0 72px;display:flex;flex-direction:column;justify-content:center;gap:26px;align-self:center}
.hero h1{margin:0;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-weight:700;font-size:74px;line-height:1.04;letter-spacing:-.03em}
.hero p{margin:0;font-size:20px;line-height:1.6;max-width:560px;color:#46506A}
.hero .arch{height:680px;border-radius:320px 320px 0 0;overflow:hidden;background:#E7E2D8}.hero .arch img{width:100%;height:100%;object-fit:cover;object-position:50% 12%;display:block}
.btns{display:flex;flex-wrap:wrap;gap:14px 20px;margin-top:6px;align-items:center;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif}
.btn{display:inline-block;padding:16px 28px;font-weight:600;font-size:15px;background:#0B2340;color:#fff;border-radius:999px}.btn:hover{background:#1B3557;color:#fff}
.btn.ghost{background:none;color:#0B2340;padding:0 0 3px;border-radius:0;border-bottom:2px solid #D4B06E}.btn.ghost:hover{color:#75581F}
.logos{display:flex;flex-wrap:wrap;gap:28px 36px;justify-content:space-between;align-items:center;padding:38px 72px;border-top:1px solid #DCD6C8;border-bottom:1px solid #DCD6C8;list-style:none;margin:0}
.logos img{display:block;height:auto;width:auto;max-height:46px;max-width:118px}.logos .big img{max-height:60px;max-width:130px}.logos .wide img{max-width:150px}
.band{margin:0;position:relative}.band img{width:100%;height:520px;object-fit:cover;display:block}
.band figcaption,.shots figcaption{font-size:14px;color:#5C6676;padding-top:10px}
.band figcaption{padding:10px 72px 0}
.shots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;padding:0 72px 88px}
.shots figure{margin:0}.shots img{width:100%;aspect-ratio:4/3;height:auto;object-fit:cover;display:block}
.side{width:100%;aspect-ratio:4/5;height:auto;object-fit:cover;display:block;margin-top:16px;max-width:460px}
.cardpic{width:calc(100% + 64px);max-width:none;margin:-32px -32px 24px;aspect-ratio:16/10;height:auto;object-fit:cover;display:block}
.posts{padding:88px 72px;display:flex;flex-direction:column;gap:36px}
.posts h2{margin:0;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-weight:700;font-size:34px;line-height:1.1;letter-spacing:-.02em}
.posts .top{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:baseline}
.posts .top a{font-weight:600;border-bottom:2px solid #D4B06E;padding-bottom:2px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:36px 28px}
.post{display:flex;flex-direction:column;gap:10px}
.post img{width:100%;aspect-ratio:3/2;height:auto;object-fit:cover;display:block;background:#EEEAE1;margin-bottom:6px}
.post .ph{aspect-ratio:3/2;background:#0B2340;color:#D4B06E;display:flex;align-items:flex-end;padding:20px;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-weight:700;font-size:22px;line-height:1.15;margin-bottom:6px}
.post time,.art time{font-size:14px;color:#5C6676}
.post b{font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-weight:700;font-size:22px;line-height:1.2;letter-spacing:-.02em}
.post span{color:#3D4756;font-size:16px;line-height:1.5}
.art{padding:72px 24px 40px;max-width:760px;margin:0 auto;width:100%}
.art .back{font-weight:600;font-size:15px;color:#75581F}
.art h1{margin:18px 0 14px;font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-weight:700;font-size:44px;line-height:1.1;letter-spacing:-.02em}
.art .dek{font-size:21px;line-height:1.5;color:#3D4756;margin:0 0 14px}
.art-img{max-width:1100px;margin:0 auto;width:100%;padding:0 24px}.art-img img{width:100%;aspect-ratio:16/9;height:auto;object-fit:cover;display:block}
.prose{padding:40px 24px 88px;max-width:760px;margin:0 auto;width:100%;font-size:19px;line-height:1.7;color:#22303F}
.prose h2{font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-weight:700;font-size:28px;line-height:1.2;letter-spacing:-.02em;color:#0B2340;margin:44px 0 12px}
.prose p{margin:0 0 20px}.prose ul{margin:0 0 20px;padding-left:22px}.prose li{margin-bottom:8px}
.prose .src{font-size:15px;color:#5C6676;border-top:1px solid #DCD6C8;padding-top:20px;margin-top:40px}
.prose .on{display:inline-block;margin-top:8px;font-weight:600;border-bottom:2px solid #D4B06E}
video.clip{width:100%;height:auto;aspect-ratio:9/16;object-fit:cover;display:block;background:#0B2340}
.vid{display:flex;flex-direction:column;gap:10px;color:#0B2340}
.vid img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:#E4DFD3}
.vid small{font-size:13px;font-weight:600;color:#75581F}
.vid b{font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-size:20px;font-weight:700;line-height:1.2;letter-spacing:-.02em}
input,select,textarea{font-family:inherit;font-size:16px;padding:14px;border:1px solid #C5BEAE;background:#fff;color:#0B2340;width:100%}
label{font-size:14px;font-weight:600;color:#3D4756}
button{font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif}.go,.posts .top a,.art .back,.prose .on{font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-size:14px}
.hp{position:absolute;left:-9999px}
.logo{height:72px;width:auto;max-width:min(190px,100%);object-fit:contain;align-self:flex-start;margin-bottom:12px;display:block}
.go{display:inline-block;margin-top:14px;font-size:15px;font-weight:600;border-bottom:2px solid #D4B06E;padding-bottom:2px;align-self:flex-start}
.reel{position:relative;display:block;aspect-ratio:9/16;overflow:hidden;background:#0B2340;color:#fff}.reel:hover{color:#fff}
.reel img{width:100%;height:100%;object-fit:cover;display:block}
.reel span{position:absolute;left:0;right:0;bottom:0;padding:56px 14px 14px;background:linear-gradient(transparent,rgba(6,20,38,.94) 55%);display:flex;flex-direction:column;gap:6px}
.reel small{font-size:12px;font-weight:600;color:#D4B06E}
.reel b{font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-size:18px;font-weight:700;line-height:1.2}
@media(max-width:820px){.hd{padding:12px 20px}.ft{padding:40px 20px}.mb{display:block}.nav{display:none;flex-direction:column;align-items:flex-start;width:100%;gap:0;font-size:17px;padding:8px 0 12px}.mt:checked~.nav{display:flex}.nav a{padding:11px 0;width:100%;border-bottom:1px solid #DCD6C8}.nav a.cta{width:auto;margin-top:14px;padding:12px 20px}.brand{font-size:19px}.brand img{height:32px}
.hero{grid-template-columns:minmax(0,1fr);padding:0 20px;gap:0}.hero-t{padding:28px 0 32px}.hero h1{font-size:38px}.hero p{font-size:17px}.hero .arch{height:420px;max-width:340px;width:100%;margin:0 auto;border-radius:170px 170px 0 0}.logos{padding:28px 20px;gap:24px 20px;justify-content:center}.logos img{max-height:36px;max-width:96px}.logos .big img{max-height:46px;max-width:104px}.logos .wide img{max-width:120px}
.band img{height:300px}.band figcaption{padding:10px 20px 0}.shots{grid-template-columns:minmax(0,1fr);padding:0 20px 56px}
.posts{padding:56px 20px}.posts h2{font-size:26px}.grid{grid-template-columns:minmax(0,1fr)}
.art{padding:40px 20px 28px}.art h1{font-size:32px}.art .dek{font-size:18px}.art-img{padding:0}.prose{padding:28px 20px 56px;font-size:18px}.prose h2{font-size:24px}
.cardpic{width:calc(100% + 48px);margin:-24px -24px 20px}}
"""


def display_size(v):
    return next(t for lim, t in DISPLAY_SIZE if v <= lim)


def retheme(body):
    """Move the page from the old cream-and-green serif look to the navy, gold, Montserrat and Aleo system."""
    body = body.replace("'Cormorant Garamond',Georgia,serif", DISPLAY).replace("'Cormorant Garamond',serif", DISPLAY)
    for old, new in COLOURS.items():
        body = body.replace(old, new)
    body = re.sub(r"letter-spacing:0\.\d+em;text-transform:uppercase", "font-weight:600", body)
    body = body.replace("text-transform:uppercase", "font-weight:600")
    body = re.sub(r'<em style="color:[^"]*">([^<]*)</em>', r"\1", body)
    body = body.replace("font-style:italic;", "").replace("font-style:italic", "")

    def style(m):
        s = m.group(1)
        if "Montserrat" in s:
            s = re.sub(r"font-size:(\d+)px", lambda x: "font-size:%dpx" % display_size(int(x.group(1))), s)
            s = re.sub(r"font-weight:(500|600)", "font-weight:700", s)
            if "font-weight" not in s:
                s = s.rstrip(";") + ";font-weight:700"
            s = re.sub(r"letter-spacing:-?[\d.]+em", "letter-spacing:-0.02em", s)
            if "letter-spacing" not in s:
                s = s.rstrip(";") + ";letter-spacing:-0.02em"
            s = re.sub(r"line-height:(0\.\d+|1(\.0\d*)?)(?=;|$)", "line-height:1.12", s)
        return 'style="%s"' % s
    return re.sub(r'style="([^"]*)"', style, body)


LOGOS = [("city-one", "City One Tourism and Travel", ""), ("k-hotels", "K Hotels", "big"), ("emiboozi", "Emiboozi", ""),
         ("white-rose", "White Rose General Trading", "big"), ("rudra-agro", "Rudra Agro", ""), ("yuti-breweriies", "Yuti Breweriies", "big"),
         ("city-one-safaris", "City One Safaris", ""), ("by-kurators", "By Kurators", "wide"), ("lumilife", "LumiLife", "")]


def logos(sizes):
    items = "".join(f'<li class="{c}"><img src="/images/mono-{n}.webp" width="{sizes["mono-" + n][0]}" height="{sizes["mono-" + n][1]}" alt="{alt}" loading="lazy" decoding="async"></li>'
                    for n, alt, c in LOGOS)
    return f'<ul class="logos" aria-label="Businesses">{items}</ul>'


def hero(picture, sizes):
    pic = picture("punit-shah-arms-crossed", "Punit Shah, founder and CEO of K Hotels Entebbe", "", True)
    pic = pic.replace(' style=""', "").replace("50vw", "45vw")
    return ('<section class="hero"><div class="hero-t"><h1>East Africa\'s four-star hotel maverick.</h1>'
            '<p>I built K Hotels into the number one hotel in Entebbe and one of Tripadvisor\'s top 25 in Africa. '
            'I now sit on boards and mentor founders across the Gulf and East Africa.</p>'
            '<div class="btns"><a class="btn" href="/board-advisory/">Board and advisory</a>'
            '<a class="btn ghost" href="/ventures/">The K Hotels story</a></div></div><div class="arch">' + pic + "</div></section>" + logos(sizes))


def fig(picture, name, alt, cap):
    return "<figure>" + picture(name, alt, "").replace(' style=""', "").replace("50vw", "33vw") + f"<figcaption>{cap}</figcaption></figure>"


def shots(picture, items, label):
    return f'<section class="shots" aria-label="{label}">' + "".join(fig(picture, *i) for i in items) + "</section>"


def band(picture, name, alt, cap, pos="50% 40%"):
    img = picture(name, alt, "").replace(' style=""', f' style="object-position:{pos}"').replace("50vw", "100vw")
    return f'<figure class="band">{img}<figcaption>{cap}</figcaption></figure>'


def after_section(body, n, extra):
    """Insert `extra` after the n-th top-level </section> (1-based)."""
    pos = -1
    for _ in range(n):
        pos = body.index("</section>", pos + 1)
    pos += len("</section>")
    return body[:pos] + extra + body[pos:]


def extras(key, body, picture):
    """Photographs added to each page so no page is text alone."""
    if key == "About":
        body = after_section(body, 2, shots(picture, [
            ("k-hotels-opening", "Guests on the terrace at the opening of K Hotels Entebbe", "K Hotels opens in Entebbe, 2018."),
            ("yuti-breweriies-opening", "The opening of the Yuti Breweriies plant in Uganda", "Opening day at Yuti Breweriies, 2020."),
            ("repatriation-charters-2020", "Repatriation charter flight organised by City One in 2020", "City One repatriation charters, 2020."),
        ], "Moments from the story"))
    elif key == "Ventures":
        body = after_section(body, 3, shots(picture, [
            ("k-hotels-lobby", "Reception and lobby at K Hotels Entebbe", "The lobby."),
            ("k-hotels-rooftop-pool", "Rooftop infinity pool at K Hotels Entebbe at dusk", "The rooftop pool."),
            ("k-hotels-classic-room", "A Classic Room at K Hotels Entebbe", "A Classic Room."),
        ], "Inside K Hotels"))
        for logo_key, name, alt in [("logo-emiboozi", "emiboozi-evening", "Emiboozi restobar in Entebbe in the evening"),
                                     ("logo-yuti-breweriies", "yuti-breweriies-yura-press", "Yuti Breweriies press briefing for Yura beer")]:
            pic = picture(name, alt, "").replace(' style=""', ' class="cardpic"').replace("50vw", "33vw")
            body = body.replace(f'<img class="logo" src="/images/{logo_key}.webp"', pic + f'<img class="logo" src="/images/{logo_key}.webp"', 1)
    elif key == "Board":
        first = body.rindex("<div", 0, body.index("<h2"))
        body = body[:first] + band(picture, "punit-shah-boardroom", "Punit Shah in a meeting with his team in the K Hotels boardroom",
                                   "In the boardroom at K Hotels, Entebbe.", "50% 35%") + body[first:]
    elif key == "Mentorship":
        body = after_section(body, 1, band(picture, "punit-shah-writing", "Punit Shah making notes at his desk",
                                           "One session a month, with notes in between.", "50% 30%"))
    elif key == "Contact":
        pic = picture("punit-shah-glass", "Punit Shah", "").replace(' style=""', ' class="side"')
        body = body.replace("</section>", pic + "</section>", 1)
    return body


# ---------------------------------------------------------------- articles
def load_articles(text):
    out = []
    for block in re.split(r"^=== ", text, flags=re.M)[1:]:
        head, _, rest = block.partition("\n")
        slug, date, image, alt, link = [x.strip() for x in head.split("|")]
        lines = rest.strip().split("\n")
        art = dict(slug=slug, date=date, image=image, alt=alt, link=link, title=lines[0][2:].strip(), dek=lines[1][2:].strip(), body=[])
        para = []

        def flush():
            if para:
                art["body"].append(("p", " ".join(para)))
                para.clear()
        for ln in lines[2:]:
            s = ln.strip()
            if not s:
                flush()
            elif s.startswith("## "):
                flush(); art["body"].append(("h2", s[3:]))
            elif s.startswith("- "):
                flush()
                if art["body"] and art["body"][-1][0] == "ul":
                    art["body"][-1][1].append(s[2:])
                else:
                    art["body"].append(("ul", [s[2:]]))
            elif s.startswith("~ "):
                flush(); art["body"].append(("src", s[2:]))
            else:
                para.append(s)
        flush()
        out.append(art)
    return sorted(out, key=lambda a: a["date"], reverse=True)


def nice_date(d):
    y, m, day = d.split("-")
    return f"{int(day)} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(m) - 1]} {y}"


def post_card(a, picture):
    e = html.escape
    img = (picture(a["image"], a["alt"], "").replace(' style=""', "").replace("50vw", "33vw") if a["image"]
           else f'<div class="ph">{e(a["title"])}</div>')
    return (f'<a class="post" href="/insights/{a["slug"]}/">{img}<time datetime="{a["date"]}">{nice_date(a["date"])}</time>'
            f'<b>{e(a["title"])}</b><span>{e(a["dek"])}</span></a>')


def posts_section(arts, picture, heading, more=False):
    top = f'<div class="top"><h2 id="articles">{heading}</h2>' + ('<a href="/insights/#articles">All articles</a>' if more else "") + "</div>"
    return f'<section class="posts" aria-labelledby="articles">{top}<div class="grid">' + "".join(post_card(a, picture) for a in arts) + "</div></section>"


def article_body(a, picture):
    e = html.escape
    parts = []
    for kind, val in a["body"]:
        if kind == "p":
            parts.append(f"<p>{e(val)}</p>")
        elif kind == "h2":
            parts.append(f"<h2>{e(val)}</h2>")
        elif kind == "ul":
            parts.append("<ul>" + "".join(f"<li>{e(v)}</li>" for v in val) + "</ul>")
        else:
            parts.append(f'<p class="src">{e(val)}</p>')
    img = ""
    if a["image"]:
        img = '<div class="art-img">' + picture(a["image"], a["alt"], "", True).replace(' style=""', "").replace("50vw", "100vw") + "</div>"
    return (f'<main id="main"><article><header class="art"><a class="back" href="/insights/#articles">All articles</a>'
            f'<h1>{e(a["title"])}</h1><p class="dek">{e(a["dek"])}</p>'
            f'<time datetime="{a["date"]}">{nice_date(a["date"])}, by Punit Shah</time></header>{img}'
            f'<div class="prose">{"".join(parts)}'
            f'<p class="src">First published on LinkedIn.<br><a class="on" href="{a["link"]}" target="_blank" rel="noopener">Read and comment on LinkedIn</a></p>'
            '</div></article></main>')
