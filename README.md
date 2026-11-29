# Hashim Salman · Media Buyer Portfolio

Live site: https://hashimsb4-oss.github.io/hashim-salman-portfolio/ (English) · [العربية](https://hashimsb4-oss.github.io/hashim-salman-portfolio/ar.html)

Senior media buyer based in Baghdad. Website × Meta funnels, Meta, TikTok, Google & YouTube campaigns, and automation.

## Editing

The site is generated, so every page and both languages share one design:

- `src/content.py`: every text, English and Arabic side by side, plus campaign data
- `src/template.html`: page structure (one section per page)
- `src/style.css` and `src/theme.css`: styles and colour palette (other palettes in `themes/`)

Run `python3 tools/build.py` after any change. It writes one real page per section
(`/`, `/work/`, `/approach/`, `/youtube/`, `/automation/`, `/contact/`, Arabic under `/ar/`),
plus `sitemap.xml`, `robots.txt` and `404.html`. All content is plain HTML, so search engines
and ChatGPT search can read it without JavaScript.

- Arabic switch: hidden for now; set `SHOW_ARABIC = True` in `tools/build.py`.
- Custom domain: change `SITE` in `tools/build.py`.
- The OpenAI Ads pixel sits in the page head of every page (`page_viewed`), and a
  `lead_created` event fires on every WhatsApp or email tap.

Contact: 0771 721 0050 · hashims.b.4@gmail.com
