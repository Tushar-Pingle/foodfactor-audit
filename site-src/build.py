#!/usr/bin/env python3
"""Build foodfactor.ca into the repo root.

Pages live in site-src/pages/*.html. Each starts with a JSON header inside an
HTML comment, then the page body. This script wraps every body in the shared
<head>, nav, footer and booking modal, and writes the result to its URL path
(e.g. services.html -> services/index.html). Output is committed, so the host
(Cloudflare Pages or Vercel) needs no build step.

    python3 site-src/build.py
"""
import json, pathlib, re, html, hashlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "site-src" / "pages"

# ---- Business details: edit here, then rebuild -------------------------------
SITE = "https://foodfactor.ca"
EMAIL = "tushar@foodfactor.ca"
PHONE_DISPLAY = None          # e.g. "(604) 555-0123"  -- None hides every phone element
PHONE_TEL = None              # e.g. "+16045550123"
BOOK_URL = "/book"            # _redirects sends this to Calendly
CITY = "Vancouver, BC"
# ------------------------------------------------------------------------------

NAV = [("/services/", "Services"), ("/sample/", "Sample report"), ("/about/", "About"), ("/contact/", "Contact")]

def phone_link(cls=""):
    if not PHONE_DISPLAY:
        return ""
    c = f' class="{cls}"' if cls else ""
    return f'<a href="tel:{PHONE_TEL}"{c}>{PHONE_DISPLAY}</a>'

def nav(path):
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if path.startswith(h) else ""}>{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<nav id="nav" aria-label="Primary">
  <a href="/" class="logo" aria-label="Food Factor home">Food <span>Factor</span></a>
  <div class="nav-right">
    <div class="nav-links">{links}</div>
    {phone_link("nav-phone")}
    <a href="{BOOK_URL}" class="nav-cta" data-book>Book a call</a>
    <button class="menu-btn" id="menuBtn" aria-label="Menu" aria-expanded="false" aria-controls="mobileMenu">
      <svg viewBox="0 0 18 18" fill="none"><path d="M1 4h16M1 9h16M1 14h16" stroke="currentColor" stroke-width="1.5"/></svg>
    </button>
  </div>
</nav>
<div class="mobile-menu" id="mobileMenu">
  <a href="/"{" aria-current=\"page\"" if path == "/" else ""}>Home</a>
  {"".join(f'<a href="{h}"{" aria-current=\"page\"" if path.startswith(h) else ""}>{t}</a>' for h, t in NAV)}
  <a href="{BOOK_URL}">Book a call →</a>
  <div class="mm-contact"><a href="mailto:{EMAIL}">{EMAIL}</a>{"<br/>" + phone_link() if PHONE_DISPLAY else ""}<br/>{CITY}</div>
</div>'''

def footer():
    phone = f"{phone_link()}" if PHONE_DISPLAY else ""
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="foot-grid">
      <div>
        <a href="/" class="logo">Food <span style="color:var(--gold)">Factor</span></a>
        <p style="margin-top:14px">Restaurant intelligence, delivered in person. POS, labour, reviews, delivery and reservations, read together.</p>
      </div>
      <div>
        <h4>Explore</h4>
        <a href="/services/">Services</a><a href="/sample/">Sample report</a><a href="/about/">About</a><a href="/privacy/">Data &amp; privacy</a>
      </div>
      <div>
        <h4>Talk</h4>
        <a href="{BOOK_URL}">Book a 20-min call</a><a href="mailto:{EMAIL}">{EMAIL}</a>{phone}
      </div>
      <div>
        <h4>Where</h4>
        <p>{CITY}<br/>Serving Vancouver, Burnaby, Richmond, North Shore and the Tri-Cities. Sessions held at your restaurant.</p>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© <span id="year">2026</span> Food Factor. Built for restaurants that want to know.</span>
      <span><a href="/privacy/">Your data stays yours</a></span>
    </div>
  </div>
</footer>'''

MODAL = '''<div class="modal-overlay" id="modal" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
  <div class="modal">
    <button class="close" onclick="closeModal()" aria-label="Close">×</button>
    <h2 id="modalTitle">Tell me about your <em>restaurant.</em></h2>
    <p class="modal-sub">Five quick fields, then pick a time. 20 minutes, no pitch deck.</p>
    <form id="leadForm">
      <div class="form-group"><label for="f-name">Your name</label><input id="f-name" type="text" name="name" autocomplete="name" required /></div>
      <div class="form-group"><label for="f-rest">Restaurant name</label><input id="f-rest" type="text" name="restaurant" autocomplete="organization" required /></div>
      <div class="form-group"><label for="f-role">Your role</label>
        <select id="f-role" name="role" required><option value="">Select one…</option><option>Owner</option><option>GM / General Manager</option><option>Chef</option><option>Operations</option><option>Other</option></select></div>
      <div class="form-group"><label for="f-email">Email</label><input id="f-email" type="email" name="email" autocomplete="email" required /></div>
      <div class="form-group"><label for="f-pos">Which POS do you use?</label>
        <select id="f-pos" name="pos" required><option value="">Select one…</option><option>Square</option><option>TouchBistro</option><option>Lightspeed</option><option>Other</option><option>Not sure</option></select></div>
      <button type="submit" class="cta-primary"><span>Choose a time</span>
        <svg width="20" height="14" viewBox="0 0 20 14" fill="none"><path d="M1 7H19M19 7L13 1M19 7L13 13" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"/></svg></button>
    </form>
  </div>
</div>'''

def head(meta):
    title = meta["title"]
    desc = meta["description"]
    url = SITE + meta["path"]
    ld = ""
    if meta["path"] == "/":
        org = {
            "@context": "https://schema.org", "@type": "ProfessionalService", "name": "Food Factor",
            "url": SITE, "email": EMAIL, "image": SITE + "/assets/og.jpg",
            "description": desc, "areaServed": "Greater Vancouver, BC",
            "address": {"@type": "PostalAddress", "addressLocality": "Vancouver", "addressRegion": "BC", "addressCountry": "CA"},
            "founder": {"@type": "Person", "name": "Tushar Pingle"},
        }
        if PHONE_TEL:
            org["telephone"] = PHONE_TEL
        ld = f'<script type="application/ld+json">{json.dumps(org)}</script>'
    return f'''<!DOCTYPE html>
<html lang="en-CA" class="no-js">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}" />
<link rel="canonical" href="{url}" />
<meta name="theme-color" content="#131F38" />
<meta property="og:site_name" content="Food Factor" />
<meta property="og:title" content="{html.escape(meta.get("og_title", title))}" />
<meta property="og:description" content="{html.escape(meta.get("og_description", desc))}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{SITE}/assets/og.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="icon" href="/favicon.svg" type="image/svg+xml" />
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;0,9..144,500;0,9..144,600;1,9..144,300;1,9..144,400&family=Inter+Tight:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="/assets/site.css?v={VERSION}" />
{meta.get("head_extra", "")}
{ld}
</head>'''

def build():
    global VERSION
    VERSION = hashlib.sha1(((ROOT / "assets/site.css").read_bytes() + (ROOT / "assets/site.js").read_bytes())).hexdigest()[:8]
    urls = []
    for f in sorted(PAGES.glob("*.html")):
        raw = f.read_text()
        m = re.match(r"\s*<!--(.*?)-->\s*", raw, re.S)
        meta = json.loads(m.group(1))
        body = raw[m.end():]
        # tokens usable inside page bodies
        body = (body.replace("{{EMAIL}}", EMAIL).replace("{{BOOK_URL}}", BOOK_URL)
                    .replace("{{PHONE_LINK}}", phone_link())
                    .replace("{{PHONE_SEP}}", (" · " + phone_link()) if PHONE_DISPLAY else "")
                    .replace("{{PHONE_ROW}}", (f'<div class="contact-row"><div class="lbl">Phone</div><div class="val">{phone_link()}<small>Call or text. If I am mid-session I will call back the same day.</small></div></div>' if PHONE_DISPLAY else "")))
        page = "\n".join([
            head(meta),
            f'<body class="{meta.get("body_class", "")}">',
            nav(meta["path"]),
            '<main id="main">', body.strip(), '</main>',
            footer(), MODAL,
            f'<script src="/assets/site.js?v={VERSION}" defer></script>',
            '</body>', '</html>', ''])
        out = ROOT / ("404.html" if meta["path"] == "/404" else (meta["path"].strip("/") + "/index.html").lstrip("/"))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page)
        if meta["path"] != "/404":
            urls.append(meta["path"])
        print("wrote", out.relative_to(ROOT))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{SITE}{u}</loc></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n")
    print("wrote sitemap.xml")

if __name__ == "__main__":
    build()
