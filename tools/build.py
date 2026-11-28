#!/usr/bin/env python3
"""Build index.html (English) and ar.html (Arabic) from src/template.html.

  src/template.html  page structure, [[key]] for text, [[@...]] for per-language parts
  src/style.css      the shared stylesheet
  src/content.py     every text in both languages, plus the data the page script renders

Edit text in content.py, layout in template.html, then run:  python3 tools/build.py
"""
import importlib.util, json, pathlib, re, sys
sys.dont_write_bytecode = True

# Set to True to show the English/Arabic switch again. ar.html is always built either way.
SHOW_ARABIC = False

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("content", ROOT / "src" / "content.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
tpl = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
css = (ROOT / "src" / "style.css").read_text(encoding="utf-8")
theme = (ROOT / "src" / "theme.css").read_text(encoding="utf-8")
themecolor = re.search(r"--cob:(#[0-9a-fA-F]{6})", theme).group(1)

ALTERNATES = ('<link rel="alternate" hreflang="en" href="https://hashimsb4-oss.github.io/hashim-salman-portfolio/">\n'
              '<link rel="alternate" hreflang="ar" href="https://hashimsb4-oss.github.io/hashim-salman-portfolio/ar.html">')

keys = set(re.findall(r"\[\[(\w+)\]\]", tpl))
missing = sorted(k for k in keys if k not in C.T)
unused = sorted(k for k in C.T if k not in keys)
if missing:
    sys.exit("build: keys used in template but missing in content.py: " + ", ".join(missing))
if unused:
    print("note: unused keys in content.py: " + ", ".join(unused))

for i, lang in enumerate(("en", "ar")):
    L = C.LANG[lang]
    data = dict(C.DATA[lang], flow=C.FLOW[lang])
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = re.sub(r"\[\[(\w+)\]\]", lambda m: C.T[m.group(1)][i], tpl)
    langlink = L["langlink"] if (SHOW_ARABIC or lang == "ar") else ""
    alternates = ALTERNATES if SHOW_ARABIC else ""
    for name, val in (("html", L["html"]), ("url", L["url"]), ("fonts", L["fonts"]), ("langlink", langlink), ("alternates", alternates),
                      ("theme", theme), ("themecolor", themecolor), ("css", css), ("langcss", L["css"]), ("data", js)):
        out = out.replace("[[@" + name + "]]", val)
    left = re.findall(r"\[\[@?\w+\]\]", out)
    if left:
        sys.exit(f"build: unreplaced placeholders in {lang}: {left[:5]}")
    name = "index.html" if lang == "en" else "ar.html"
    (ROOT / name).write_text(out, encoding="utf-8")
    print(f"{name} written ({len(out)//1024} KB)")
