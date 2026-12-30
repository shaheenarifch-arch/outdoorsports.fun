#!/usr/bin/env python3
"""Gives every inner page the same header, footer and look as the home page.

Runs on each push (see .github/workflows/product-carousel.yml), so posts added by the
blog bot get the new look too. Safe to run again and again: it replaces its own parts.
Article text, affiliate links and SEO tags are not changed. The styles are in assets/css/osf-pages.css.
Try it here first:  python3 tools/page_shell.py --check
"""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = '<link rel="stylesheet" href="/assets/css/osf-pages.css?v=3" data-osf>'
TRIPS = [("camp", "Camp"), ("hike", "Hike and run"), ("hunt", "Hunt"), ("boat", "Fish and boat"),
         ("ride", "Ride"), ("train", "Train at home"), ("backyard", "Backyard")]
TRIPS_ES = ["Acampar", "Senderismo y running", "Caza", "Pesca y barco", "Bici", "Entrenar en casa", "Jardín"]
# First match wins; anything else is a camping page.
RULES = [("hunt", r"hunt|camo|whitetail|elk"), ("ride", r"bike|rack|hitch|scooter|cycl"),
         ("backyard", r"ice-m|snowflake|storage|backyard|pool|trampoline"),
         ("boat", r"fish|boat|kayak|marine"), ("train", r"treadmill|gym|fitness|walking-pad"),
         ("hike", r"hik|backpack|ultralight|healthy|running|merino|^(about|contact|privacy|terms|affiliate|author|404|sp|uae|saudi)")]
GROUND = {"camp": "1597113366853-fea190b6cd82", "hike": "1652305461546-bf0a76934433", "hunt": "1665933602998-5bf05d3bb57e",
          "boat": "1597113365542-bb91d3d7e1c2", "ride": "1660300734218-bcfa7a23e6f7", "train": "1684726852193-9b21df44ad44",
          "backyard": "1623831260338-17ab6bc28b5a"}
AFF = re.compile(r"awin1\.com|linksynergy|amazon\.com/|amzn\.to|urtrackinglink|tpo\.")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
SOCIAL = re.search(r'<div class="fs-soc".*?</div>', HOME, re.S).group(0)
BADGE = re.search(r"<!-- gs-powered-by -->.*?</div>", HOME, re.S).group(0)
HANDLER = re.search(r'<script id="w3f-handler">.*?</script>', HOME, re.S).group(0)


def trip(rel):
    rel = re.sub(r"^blog/", "", rel)
    return next((t for t, rx in RULES if re.search(rx, rel)), "camp")


def links(items):
    return "".join(f'<li><a href="{a}">{b}</a></li>' for a, b in items)


def header(es):
    nav = [("/", "English"), ("/contact/", "Contacto")] if es else [("/#camp", "Gear by trip"), ("/blog/", "Guides"), ("/contact/", "Contact")]
    return ('<header class="osf-bar" data-osf><a class="osf-logo" href="%s">Outdoor Sports Fun</a><nav aria-label="%s">%s</nav></header>'
            % ("/sp/" if es else "/", "Principal" if es else "Main", "".join(f'<a href="{a}">{b}</a>' for a, b in nav)))


def footer(form, es):
    names = TRIPS_ES if es else [b for _, b in TRIPS]
    trips = links([("/#" + t[0], n) for t, n in zip(TRIPS, names)])
    if es:
        t = ("Guía independiente de material deportivo y de aire libre.", "Actividades", "Sitio", "Legal")
        site = [("/blog/", "Guías (en inglés)"), ("/about/", "Quiénes somos"), ("/contact/", "Contacto"), ("/", "English version")]
        policy = [("/affiliate-disclosure/", "Enlaces de afiliado"), ("/privacy/", "Privacidad"), ("/terms/", "Condiciones")]
        legal = "© 2026 outdoorsports.fun. Los nombres de productos y marcas pertenecen a sus dueños. Este sitio no lo gestiona ninguna de las marcas."
    else:
        t = ("Independent guide to hand-picked outdoor gear from trusted brands.", "Trips", "Site", "Policy")
        site = [("/blog/", "Guides"), ("/about/", "About us"), ("/contact/", "Contact us"), ("/sitemap.xml", "Sitemap")]
        policy = [("/affiliate-disclosure/", "Affiliate disclosure"), ("/privacy/", "Privacy policy"), ("/terms/", "Terms of use")]
        legal = "© 2026 outdoorsports.fun. All product names and trademarks are the property of their respective owners. This site is not operated by any featured brand."
    news = f'<div class="osf-news"><p>Get new picks and deals by email</p>{form}</div>' if form else ""
    return (f'<footer class="osf-foot" data-osf>{news}<div class="foot"><div class="foot-me"><h3>Outdoor Sports Fun</h3><p>{t[0]}</p>'
            f'<p class="foot-reach"><a href="mailto:agents@getservices.ai">agents@getservices.ai</a><a href="tel:+13137291534">313-729-1534</a></p>{SOCIAL}</div>'
            f'<div class="foot-trips"><h3>{t[1]}</h3><ul>{trips}</ul></div><div><h3>{t[2]}</h3><ul>{links(site)}</ul></div>'
            f'<div><h3>{t[3]}</h3><ul>{links(policy)}</ul></div></div><div class="foot-end"><p class="legal">{legal}</p>{BADGE}</div></footer>')


# Card photos for guides whose own page has no fitting photo (Unsplash, all real photos).
CARD = {"outdoor-fun-sports-healthy-lifestyle": "1591268245679-cb25f3116aa8", "best-camping-table": "1681263910901-a7285c1aea30",
        "koa-tent-sites-vs-rv-sites-vs-cabins": "1681263655662-0592fbcec3e1", "best-bike-racks-by-vehicle-type": "1583073438286-344990a97638",
        "first-time-camping-gear-checklist": "1508873696983-2dfd5898f08b", "best-lightweight-camping-tent-for-backpacking-trips": "1746824104470-3a57228b1780",
        "best-outdoor-gear-2026-guide": "1585365341416-307e4fa22402", "camping-fridge-vs-cooler-which-to-buy": "1550720295-a59523cb8872",
        "how-to-load-ebike-with-ramp-no-back-pain": "1624243519828-52a0f2c88af3", "whitetail-elk-hunting-kits-whats-included": "1606003115704-2a8a55b3a398"}
# For later posts that arrive without a photo: the first one here that no other card uses.
SPARE = {"camp": ["1623431634704-e9d3ddf416f4", "1599533680895-745e30418674", "1775153014248-958ec46151d4", "1698521660341-2392b5639034"],
         "ride": ["1681261669206-c653789dc7bb", "1705333843245-96800e365473"], "hunt": ["1509034363274-3c9512645864"],
         "hike": ["1782212790904-5b658b182ffc", "1797395993328-32359be49215"]}


def thumb(slug, used):
    """Best photo for a guide card, never the same one twice."""
    unsplash = lambda i: f"https://images.unsplash.com/photo-{i}?auto=format&amp;fit=crop&amp;q=60&amp;w=700&amp;h=440"
    options = [unsplash(CARD[slug])] if slug in CARD else []
    if (ROOT / "images/blog" / f"{slug}.jpg").exists():
        options.append(f"/images/blog/{slug}.jpg")
    for p in (ROOT / "blog" / f"{slug}.html", ROOT / "blog" / slug / "index.html"):
        if p.exists():
            m = re.search(r'<figure class="hero-image".*?<img[^>]*src="([^"]+)"', p.read_text(encoding="utf-8"), re.S)
            if m and not re.search(r"og-image|display-ad", m.group(1)):
                options.append(m.group(1).replace("https://outdoorsports.fun", ""))
    options += [unsplash(i) for i in SPARE.get(trip(slug), []) + [GROUND[trip(slug)]]]
    best = next((o for o in options if o not in used), options[-1])
    used.add(best)
    return best


def guide_list(s):
    used = set()
    def item(m):
        body = re.sub(r'<a class="g-i".*?</a>', "", m.group(1), flags=re.S)
        a = re.search(r'<a href="([^"]+)"', body)
        if not a:
            return m.group(0)
        body = body.replace(" | Outdoor Sports Fun</a>", "</a>")
        slug = a.group(1).replace("/blog/", "").strip("/")
        return f'<li><a class="g-i" href="{a.group(1)}" tabindex="-1" aria-hidden="true"><img src="{thumb(slug, used)}" alt="" width="700" height="440" loading="lazy" decoding="async"></a>{body}</li>'
    i = s.find("<h2>All guides</h2>")
    if i < 0:
        return s
    a = s.find("<ul", i)
    b = s.find("</ul>", a)
    lis = re.sub(r"<li>(.*?)</li>", item, s[a:b][s[a:b].find(">") + 1:], flags=re.S)
    return s[:a] + '<ul class="guides">' + lis + s[b:]


def shell(rel, s):
    es, t = rel.startswith("sp/"), trip(rel)
    s = re.sub(r'<link rel="stylesheet" href="/assets/css/osf-pages\.css[^>]*>', "", s)
    s = s.replace("</head>", CSS + "</head>", 1)
    kind = "guides-page" if rel == "blog/index.html" else "sp-page" if es else ""
    cls = f"osf t-{t} {kind}".strip()
    s = re.sub(r"<body([^>]*)>", lambda m: "<body" + re.sub(r'\s*class="[^"]*"', "", m.group(1)) + f' class="{cls}">', s, count=1)
    # Header: replace the page's own site header, or add one where it had none.
    start = re.search(r"<body[^>]*>", s).end()
    m = re.compile(r'\s*<header class="(?:osf-bar|bb-header|top|site-head)".*?</header>', re.S).match(s, start)
    s = s[:start] + "\n" + header(es) + s[m.end() if m else start:]
    # Disclosure: every page with partner links says so near the top.
    body = s[start:s.find("<footer") if "<footer" in s else len(s)]
    if AFF.search(body) and not re.search(r"commission|comisión", body):
        note = ("Los enlaces a tiendas son de afiliado: podemos ganar una comisión, sin coste extra para ti." if es else
                "Some links on this page are affiliate links. We may earn a commission if you buy through them, at no extra cost to you.")
        s = s.replace("</h1>", f'</h1><p class="disclosure">{note} <a href="/affiliate-disclosure/">{"Más información" if es else "Read more"}</a>.</p>', 1)
    # Footer, keeping the page's own sign-up form.
    form = re.search(r'<form class="fs-nl".*?</form>', s, re.S)
    foot = footer(form.group(0) if form else "", es)
    if "<footer" in s:
        a, b = s.rfind("<footer"), s.rfind("</footer>") + 9
        s = s[:a] + foot + s[b:]
    else:
        s = re.sub(r"\s*<!-- gs-powered-by --><div class=\"gs-powered-by\".*?</div>", "", s, flags=re.S)
        s = s.replace("</body>", foot + "</body>", 1)
    if form and 'id="w3f-handler"' not in s:
        s = s.replace("</body>", HANDLER + "</body>", 1)
    return guide_list(s) if rel == "blog/index.html" else s


def main():
    check, changed = "--check" in sys.argv, 0
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel == "index.html" or rel.startswith((".", "node_modules/", "google")):
            continue
        s = p.read_text(encoding="utf-8")
        if "<body" not in s or 'http-equiv="refresh"' in s.lower():
            continue
        new = shell(rel, s)
        if new != s:
            changed += 1
            if not check:
                p.write_text(new, encoding="utf-8")
    print("pages to update:" if check else "pages updated:", changed)


main()
