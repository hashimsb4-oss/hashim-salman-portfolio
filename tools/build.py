#!/usr/bin/env python3
"""Build the site from src/: one real page per section, English at the root and Arabic under ar/.

  src/template.html  page structure, [[key]] for text, [[@...]] for parts the build fills in
  src/style.css      the shared stylesheet; src/theme.css holds the colour palette
  src/content.py     every text in both languages, plus campaign data

Every page's content is written as plain HTML, so search engines and ChatGPT can read it
without running JavaScript. Edit content.py / template.html, then run:  python3 tools/build.py
"""
import html, importlib.util, json, pathlib, re, sys, datetime
sys.dont_write_bytecode = True

# Set to True to show the English/Arabic switch again. The Arabic pages are always built either way.
SHOW_ARABIC = False
# Change when a custom domain is connected (keep the trailing slash).
SITE = "https://hashimsb4-oss.github.io/hashim-salman-portfolio/"

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("content", ROOT / "src" / "content.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
tpl = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
css = (ROOT / "src" / "style.css").read_text(encoding="utf-8")
theme = (ROOT / "src" / "theme.css").read_text(encoding="utf-8")
themecolor = re.search(r"--cob:(#[0-9a-fA-F]{6})", theme).group(1)

PAGES = ["home", "work", "approach", "youtube", "automation", "contact"]
PATH = {p: ("" if p == "home" else p + "/") for p in PAGES}
LANGBASE = {"en": "", "ar": "ar/"}
OLD_HASHES = {"work": "work", "results": "work", "approach": "approach", "funnel": "approach",
              "youtube": "youtube", "automation": "automation", "contact": "contact"}
E = lambda s: html.escape(str(s), quote=True)

# ---------- checks ----------
keys = set(re.findall(r"\[\[(\w+)\]\]", tpl))
used_by_build = {"title", "desc", "og_desc"} | {f"{k}_{p}" for k in ("pt", "pd") for p in PAGES if p != "home"}
missing = sorted(k for k in keys | (used_by_build - {"og_desc"}) if k not in C.T)
if missing:
    sys.exit("build: keys missing in content.py: " + ", ".join(missing))
unused = sorted(k for k in C.T if k not in keys and k not in used_by_build)
if unused:
    print("note: unused keys in content.py: " + ", ".join(unused))

# ---------- pieces rendered at build time (were rendered by JavaScript before) ----------
ADS = [("AD-10", 245, .29), ("AD-6", 211, .35), ("AD-7", 167, .43), ("AD-5", 307, .48), ("AD-11", 137, .52), ("AD-8", 113, .53),
       ("AD-4", 172, .61), ("AD-1", 101, .72), ("AD-3", 76, .80), ("AD-12", 217, .81), ("AD-2", 80, .91)]

def atc_bars(L):
    return "".join(f'<div class="bar{" best" if i == 0 else ""}"><span>{n}</span><div class="tr"><div class="fl" style="width:{c/.91*100:.1f}%">'
                   f'{r} {E(L["carts"])}</div></div><b>${c:.2f}</b></div>' for i, (n, r, c) in enumerate(ADS))

def shot(f, cap):
    return (f'<figure class="shot"><div class="chrome"><i></i><i></i><i></i></div><button data-zoom="img/{f}.webp">'
            f'<img src="img/{f}.webp" alt="{E(cap)}" loading="lazy"></button><figcaption>{E(cap)}</figcaption></figure>')

def cases(D):
    L, out = D["l"], []
    for c in D["cases"]:
        s = "".join(f'<div class="stat"><b>{E(b)}</b><span>{E(l)}</span></div>' for b, l in c.get("s", []))
        tbl = ""
        if c.get("table"):
            h = c["table"][0]
            head = "".join(f'<th{" class=\"num\"" if i > 1 else ""}>{E(x)}</th>' for i, x in enumerate(h))
            rows = "".join("<tr>" + "".join(f'<td data-l="{E(h[i])}"{" class=\"num\"" if i > 1 else ""}>{E(v)}</td>' for i, v in enumerate(r)) + "</tr>" for r in c["table"][1:])
            tbl = f'<div class="scroll mt"><table class="stack"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
        out.append(
            f'<article class="case" data-p="{c["p"]}"{" data-narrow" if c.get("narrow") else ""}>\n'
            f' <div class="shots">{"".join(shot(f, cap) for f, cap in c["imgs"])}</div>\n'
            f' <div><p class="kick">{E(c["k"])}</p><h2 style="font-size:clamp(24px,2.6vw,32px)">{E(c["t"])}</h2><p class="lede" style="font-size:16px">{E(c["d"])}</p>\n'
            + (f' <div class="stats mt">{s}</div>\n' if s else "")
            + (f' <h3 class="mt" style="font-size:17px">{E(c["bars"])}</h3><div class="bars">{atc_bars(L)}</div>\n' if c.get("bars") else "")
            + (f' {tbl}\n' if tbl else "")
            + (f' <p class="mt"><a href="{c["link"][0]}" style="font-weight:600;color:var(--cobd)">{E(c["link"][1])}</a></p>\n' if c.get("link") else "")
            + ' </div></article>')
    return "\n".join(out)

def yt_bars(D):
    return "".join(f'<div class="bar" style="grid-template-columns:minmax(0,9em) minmax(0,1fr) 56px"><span style="color:var(--dmute);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{E(a["short"])}</span>'
                   f'<div class="tr"><div class="fl" style="width:{a["vr"]/31*100:.1f}%"></div></div><b>{a["vr"]}%</b></div>' for a in D["yt"])

def yt_cards(D):
    L = D["l"]
    return "".join(
        f'<div class="ytc"><figure class="shot"><button data-zoom="img/{a["img"]}.webp"><img src="img/{a["img"]}.webp" alt="{E(L["ytAlt"] + " " + a["t"])}" loading="lazy"></button>'
        f'<figcaption>{E(L["ytCap"])}</figcaption></figure><div><span class="pill">{E(a["len"])}</span><h3 style="margin-top:12px;font-size:24px">{E(a["t"])}</h3>'
        f'<dl><div><dt>{E(L["imp"])}</dt><dd>{a["imp"]}</dd></div><div><dt>{E(L["tv"])}</dt><dd>{a["v"]}</dd></div><div><dt>{E(L["vr"])}</dt><dd>{a["vr"]}%</dd></div>'
        f'<div><dt>{E(a["k"])}</dt><dd>{a["kv"]}</dd></div><div><dt>{E(L["spend"])}</dt><dd>{a["cost"]}</dd></div></dl></div></div>' for a in D["yt"])

def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def schema(lang, i, page):
    url = SITE + LANGBASE[lang] + PATH[page]
    person = {"@type": "Person", "@id": SITE + "#person", "name": "Hashim Salman", "alternateName": ["Hashim Salman Bashar", "هاشم سلمان"],
              "jobTitle": "Senior Media Buyer", "url": SITE, "image": SITE + "img/portrait.webp",
              "email": "mailto:hashims.b.4@gmail.com", "telephone": "+9647717210050",
              "address": {"@type": "PostalAddress", "addressLocality": "Baghdad", "addressCountry": "IQ"},
              "knowsLanguage": ["ar", "en"],
              "knowsAbout": ["Media buying", "Meta Ads", "Instagram Ads", "TikTok Ads", "Google Ads", "YouTube Ads", "LinkedIn Ads",
                             "Meta Pixel", "Conversions API", "Performance marketing", "Lead generation", "WhatsApp marketing", "Marketing automation"]}
    graph = [person]
    if page == "home":
        graph += [
            {"@type": "ProfessionalService", "@id": SITE + "#service", "name": "Hashim Salman · Media Buying", "url": SITE,
             "image": SITE + "img/og.jpg", "telephone": "+9647717210050", "email": "hashims.b.4@gmail.com",
             "address": {"@type": "PostalAddress", "addressLocality": "Baghdad", "addressCountry": "IQ"},
             "areaServed": [{"@type": "Country", "name": "Iraq"}, {"@type": "Place", "name": "Middle East"}],
             "founder": {"@id": SITE + "#person"},
             "serviceType": ["Media buying", "Meta ads management", "TikTok ads", "Google and YouTube ads",
                             "Website and Meta Pixel tracking setup", "Lead generation", "Marketing automation"]},
            {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Hashim Salman", "inLanguage": lang, "publisher": {"@id": SITE + "#person"}}]
    graph.append({"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": strip(C.T["title" if page == "home" else "pt_" + page][i]),
                  "inLanguage": lang, "about": {"@id": SITE + "#person"}})
    if page == "approach":
        qs = [("q" + n, "a" + n) for n in "512346"]
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang,
                      "mainEntity": [{"@type": "Question", "name": strip(C.T[q][i]),
                                      "acceptedAnswer": {"@type": "Answer", "text": strip(C.T[a][i])}} for q, a in qs]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>'

# ---------- split the template ----------
SEC = {m.group(1): m.group(0) for m in re.finditer(r'<section class="view[^"]*" data-view="(\w+)">.*?</section>', tpl, re.S)}
assert list(SEC) == PAGES, list(SEC)
first = tpl.index("<!-- ============ HOME")
last = tpl.index("</main>")
HEAD, TAIL = tpl[:first], tpl[last:]

def build_page(lang, i, page):
    L, D = C.LANG[lang], C.DATA[lang]
    depth = (1 if page != "home" else 0) + (1 if lang == "ar" else 0)
    pre = "../" * depth
    url = SITE + LANGBASE[lang] + PATH[page]
    sec = SEC[page].replace('class="view', 'class="view on', 1)
    sec = (sec.replace('<div id="cases" class="mt"></div>', f'<div id="cases" class="mt">\n{cases(D)}\n</div>')
              .replace('<div class="bars" id="ytBars"></div>', f'<div class="bars" id="ytBars">{yt_bars(D)}</div>')
              .replace('<div class="mt2" id="ytCards"></div>', f'<div class="mt2" id="ytCards">{yt_cards(D)}</div>')
              .replace('<div class="flow" data-flow></div>', f'<div class="flow" data-flow>{C.FLOW[lang]}</div>'))
    nxt = PAGES[(PAGES.index(page) + 1) % len(PAGES)]
    nextp = (f'<a class="nextp" href="#{nxt}"><span><small>{E(D["l"]["nextPage"])}</small><b>{E(D["names"][nxt])}</b>'
             f'<small>{E(D["blurb"][nxt])}</small></span><i aria-hidden="true">{D["l"]["arrow"]}</i></a>\n</section>')
    sec = sec[: sec.rindex("</section>")] + nextp
    out = HEAD + "<!-- " + page + " -->\n" + sec + "\n" + TAIL
    out = re.sub(r"\[\[(\w+)\]\]", lambda m: C.T[m.group(1)][i], out)
    # links between pages, then assets, all relative so the site works on any domain or folder
    def page_href(p, lg=lang):
        target = LANGBASE[lg] + PATH[p]
        return pre + target if (pre + target) else "./"
    out = re.sub(r'href="#(\w+)"', lambda m: f'href="{page_href(m.group(1))}"' if m.group(1) in PAGES else m.group(0), out)
    out = out.replace('src="img/', f'src="{pre}img/').replace('data-zoom="img/', f'data-zoom="{pre}img/')
    # current page in the menus
    cur = page_href(page)
    out = re.sub(rf'(<a href="{re.escape(cur)}")(>)', r'\1 aria-current="page"\2', out)
    # language switch
    other = "ar" if lang == "en" else "en"
    langlink = ""
    if SHOW_ARABIC or lang == "ar":
        label, hl, title = ("العربية", "ar", "النسخة العربية") if other == "ar" else ("English", "en", "English version")
        langlink = f'<a class="lang" id="langLink" href="{page_href(page, other)}" hreflang="{hl}" lang="{hl}" title="{title}">{label}</a>'
    alternates = ""
    if SHOW_ARABIC:
        alternates = "\n".join(f'<link rel="alternate" hreflang="{lg}" href="{SITE + LANGBASE[lg] + PATH[page]}">' for lg in ("en", "ar"))
        alternates += f'\n<link rel="alternate" hreflang="x-default" href="{SITE + PATH[page]}">'
    robots = '' if (lang == "en" or SHOW_ARABIC) else '<meta name="robots" content="noindex">'
    redirect = ""
    if page == "home":
        m = {k: page_href(v).replace(pre, "", 1) if pre else page_href(v) for k, v in OLD_HASHES.items()}
        redirect = ('<script>(function(){var m=' + json.dumps(m) + ',h=location.hash.slice(1);'
                    'if(m[h]){window.__redirecting=true;location.replace(m[h]);}})();</script>\n')
    ptitle = C.T["title" if page == "home" else "pt_" + page][i]
    pdesc = C.T["desc" if page == "home" else "pd_" + page][i]
    labels = json.dumps({k: D["l"][k] for k in ("menuOpen", "menuClose", "zoomIn", "fit", "waHi", "waFrom", "waNeed", "waBud", "waReady")},
                        ensure_ascii=False).replace("</", "<\\/")
    for name, val in (("html", L["html"]), ("url", url), ("fonts", L["fonts"]), ("langlink", langlink), ("alternates", alternates),
                      ("robots", robots), ("redirect", redirect), ("ptitle", E(strip(ptitle))), ("pdesc", E(strip(pdesc))),
                      ("page", page), ("pagename", E(D["names"][page])), ("schema", schema(lang, i, page)),
                      ("theme", theme), ("themecolor", themecolor), ("css", css), ("langcss", L["css"]), ("data", labels)):
        out = out.replace("[[@" + name + "]]", val)
    left = re.findall(r"\[\[@?\w+\]\]", out)
    if left:
        sys.exit(f"build: unreplaced placeholders in {lang}/{page}: {left[:5]}")
    dest = ROOT / LANGBASE[lang] / PATH[page] / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding="utf-8")
    return dest

for i, lang in enumerate(("en", "ar")):
    for page in PAGES:
        d = build_page(lang, i, page)
        print(f"{d.relative_to(ROOT)} ({d.stat().st_size // 1024} KB)")

# old single-page Arabic address -> new Arabic home, keeping any #section
(ROOT / "ar.html").write_text(
    '<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
    '<title>هاشم سلمان</title><script>var h=location.hash.slice(1),m={"work":"work/","results":"work/","approach":"approach/","funnel":"approach/",'
    '"youtube":"youtube/","automation":"automation/","contact":"contact/"};location.replace("ar/"+(m[h]||""));</script>'
    '<meta http-equiv="refresh" content="0;url=ar/"></head><body><a href="ar/">ar/</a></body></html>', encoding="utf-8")

# not-found page: sends visitors to the home page
(ROOT / "404.html").write_text(
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Page not found · Hashim Salman</title>'
    f'<meta http-equiv="refresh" content="3;url={SITE}"></head><body style="font:16px system-ui;padding:40px">'
    f'<p>This page has moved. <a href="{SITE}">Go to the home page</a>.</p></body></html>', encoding="utf-8")

# sitemap (only pages meant for search) and robots.txt
today = datetime.date.today().isoformat()
langs = ("en", "ar") if SHOW_ARABIC else ("en",)
urls = "".join(f"<url><loc>{SITE + LANGBASE[lg] + PATH[p]}</loc><lastmod>{today}</lastmod></url>" for lg in langs for p in PAGES)
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
(ROOT / "robots.txt").write_text(
    "# Search engines and AI search (ChatGPT search, Bing, Google) are welcome.\n"
    "User-agent: *\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: ChatGPT-User\nAllow: /\n\n"
    "User-agent: GPTBot\nAllow: /\n\nUser-agent: Googlebot\nAllow: /\n\nUser-agent: Bingbot\nAllow: /\n\n"
    f"Sitemap: {SITE}sitemap.xml\n", encoding="utf-8")
print("sitemap.xml, robots.txt, 404.html, ar.html written")
