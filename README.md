# ThePunitShah

The website for thepunitshah.com: a fast static site built from the design files.

## Build

    python3 build.py

This writes the finished site to `public/`. Deploy that folder as it is.

- **Netlify:** build command `python3 build.py`, publish directory `public`. The contact form uses Netlify Forms and works with no extra setup.
- **Cloudflare Pages:** same build command and output directory. The contact form then needs a form handler (a Pages Function or a form service), because Netlify Forms only runs on Netlify.

## What is in here

- `design/` the page designs (one HTML file per page, plus `canvas.json`). Edit content here.
- `src/images/` photos as WebP, in two sizes. `src/fonts/` self-hosted fonts.
- `src/llms.txt` the plain-text summary for AI assistants. `src/site.json` the contact address. `src/crawlers.json` the crawlers named in robots.txt.
- `build.py` turns the designs into the site: shared header and footer, phone layout, page titles and descriptions, JSON-LD (Person, WebSite, FAQPage, Hotel, BreadcrumbList), `sitemap.xml`, `robots.txt`, `llms.txt`, `_headers`.
- `public/` the built site.

## Before launch

- Point thepunitshah.com at the new host and fix the 522 timeout on the old origin.
- Redirect `www` to the bare domain (or the reverse) with a 301.
- Submit `https://thepunitshah.com/sitemap.xml` in Google Search Console and Bing Webmaster Tools.
- Trophy photos are not included yet: the Awards section on the Press page is text only until the original files are added.
