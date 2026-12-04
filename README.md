# foodfactor.ca

Static marketing site for Food Factor. No framework, no runtime build: the HTML
in the repo root is what gets served.

| Path | Page |
|---|---|
| `/` | Home: the pitch, findings, method, offer, FAQ |
| `/services/` | Profit Audit + Monthly Intelligence tiers (Essentials, Growth, Premier) |
| `/sample/` | Sample report gallery, links to `/sample.pdf` |
| `/about/` | Founder and principles |
| `/contact/` | Calendly embed, email, phone |
| `/privacy/` | How client data is handled |

Short links for email and print (in `_redirects` for Cloudflare, `vercel.json` for Vercel):
`/book`, `/call`, `/meet` → Calendly · `/report` → sample PDF · `/audit`, `/pricing` → services.

## Editing

Page bodies live in `site-src/pages/*.html`; nav, footer, `<head>` and the booking
modal are shared in `site-src/build.py`. After any edit:

```bash
python3 site-src/build.py   # rewrites */index.html, 404.html, sitemap.xml
```

Commit the generated files. Business details (email, phone, booking link) are
constants at the top of `build.py`. The phone number is hidden everywhere until
`PHONE_DISPLAY` and `PHONE_TEL` are set.

Styles: `assets/site.css`. Behaviour: `assets/site.js`.

## Hosting

Currently Vercel (auto-deploys `main`). Moving to Cloudflare: see
[`docs/CLOUDFLARE_MIGRATION.md`](docs/CLOUDFLARE_MIGRATION.md).
