# Hashim Salman · Media Buyer Portfolio

Live site: https://hashimsb4-oss.github.io/hashim-salman-portfolio/ (English) · [العربية](https://hashimsb4-oss.github.io/hashim-salman-portfolio/ar.html)

Senior media buyer based in Baghdad. Website × Meta funnels, Meta, TikTok, Google & YouTube campaigns, and automation.

## Editing

Both pages are generated, so English and Arabic always share the same design:

- `src/content.py`: every text, in English and Arabic side by side, plus the campaign data
- `src/template.html`: page structure
- `src/style.css`: styles
- `src/theme.css`: the colour palette (charcoal & lime). Other palettes are in `themes/`; copy one over `src/theme.css` to switch

The Arabic switch is hidden for now: set `SHOW_ARABIC = True` in `tools/build.py` to bring it back.

After any change run `python3 tools/build.py`. It writes `index.html` (English) and `ar.html` (Arabic).
Images live in `img/`.

Contact: 0771 721 0050 · hashims.b.4@gmail.com
