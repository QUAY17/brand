# Brand

Personal brand hub for Jennifer Quay Minnich. It serves [www.quay-cncpts.com](https://www.quay-cncpts.com) and holds the brand identity and LinkedIn copy.

## Structure

```text
index.html, favicon.svg, CNAME   Live site, served by GitHub Pages from the repo root
brand-assets/                    Logo and favicon SVG masters, design pages, build-assets.py
linkedin/                        LinkedIn profile copy and banner
```

Do not move or delete `CNAME`; see [CNAME.README.md](CNAME.README.md). After cloning, run `git config core.hooksPath .githooks` to turn on the guard hook.

## Brand assets

`python brand-assets/build-assets.py` renders the SVG masters to PNG and ICO in `brand-assets/exports/`.

## Brand voice

All copy follows the brand voice guidelines in `.claude/`: lead with outcomes, use strong active verbs, name specific tools, no filler.
