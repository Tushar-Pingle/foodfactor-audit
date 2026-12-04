# Moving foodfactor.ca from Vercel to Cloudflare

Everything in the repo is ready. These steps are done by hand in the Cloudflare
and Wix dashboards. Total hands-on time: about 30 minutes, plus DNS propagation
(usually under an hour, up to 24h).

**The one thing that can go wrong is email.** `tushar@foodfactor.ca` depends on
the MX and TXT records currently at Wix. Step 2 is about copying those exactly.

## 0. Before you start (5 min)

- [ ] Merge the website PR so `main` has the new site (Vercel keeps serving it meanwhile).
- [ ] In Wix: **Domains → foodfactor.ca → Manage DNS records**. Screenshot or export every
      record. Note especially:
  - **MX** records (mail delivery: Google Workspace, Zoho, etc.)
  - **TXT** records: SPF (`v=spf1 …`), DKIM, DMARC (`_dmarc`), any `google-site-verification`
  - **CNAME** records for mail (e.g. DKIM keys) or anything else
  - The **A / CNAME** pointing at Vercel (`76.76.21.21` / `cname.vercel-dns.com`)

## 1. Deploy the site on Cloudflare (10 min)

Recommended: **Workers with static assets** (Cloudflare's current default for new
sites; static requests are free). The repo includes `wrangler.jsonc` and
`.assetsignore` for this.

1. Create a free Cloudflare account at dash.cloudflare.com.
2. **Workers & Pages → Create → Import a repository** → connect GitHub → pick
   `Tushar-Pingle/foodfactor-audit`.
3. Build command: *leave empty*. Deploy command: `npx wrangler deploy` (the default).
   Production branch: `main`.
4. Deploy. You get a `*.workers.dev` URL. Click through every page, the sample PDF,
   and `/book` (should land on Calendly).

Fallback if the Workers flow gives you trouble: **Workers & Pages → Create → Pages →
Connect to Git**, framework preset *None*, build command empty, build output
directory `/`. `_headers`, `_redirects` and `404.html` work the same.

## 2. Move DNS from Wix to Cloudflare (10 min + propagation)

The domain stays registered at Wix; only DNS moves.

1. Cloudflare: **Add a domain** → `foodfactor.ca` → **Free** plan.
2. Cloudflare imports existing records. **Compare against your Wix export line by
   line.** Add anything missing, especially MX, SPF, DKIM, DMARC.
   - Mail records (MX, DKIM CNAMEs) must be **DNS only** (grey cloud).
   - Delete the imported Vercel A/CNAME for `@` and `www`; step 3 replaces them.
3. Cloudflare shows two nameservers (e.g. `xxx.ns.cloudflare.com`). Copy them.
4. Wix: unassign the domain from any Wix site if it is assigned, then
   **Domains → foodfactor.ca → Advanced → Change name servers** → enter both
   Cloudflare nameservers. (Wix help: "Changing Nameserver (NS) Records for a Wix Domain".)
5. Wait for Cloudflare to email that the domain is **Active**.

## 3. Point the domain at the new site (5 min)

1. Workers & Pages → your project → **Settings → Domains & Routes → Add → Custom domain**
   → `foodfactor.ca`. Repeat for `www.foodfactor.ca`. Cloudflare creates the
   records and the SSL certificate.
2. Redirect www to the apex: **Rules → Redirect Rules → Create** → template
   "Redirect from WWW to root", status 301, preserve query string.
3. SSL/TLS → Overview → mode **Full (strict)**. Edge Certificates → **Always Use HTTPS** on.

## 4. Verify (5 min)

- [ ] `https://foodfactor.ca` and `https://www.foodfactor.ca` both load the new site
- [ ] `https://foodfactor.ca/book` → Calendly; `/report` → sample PDF
- [ ] Send yourself an email to `tushar@foodfactor.ca` from another account, and reply
      from it. Check the reply isn't flagged as spam (SPF/DKIM intact).
- [ ] Paste the URL into a LinkedIn post composer: the preview card shows the new image

## 5. Afterwards

- **Analytics:** project → Metrics / **Web Analytics → Enable** (cookie-free, no code change).
- **Vercel:** keep the project for a week as a fallback, then remove the domain and
  delete the project.
- **Rollback**, if anything breaks: in Cloudflare DNS, replace the custom-domain
  records with an `A @ 76.76.21.21` and `CNAME www cname.vercel-dns.com` (DNS only).
  Vercel serves again within minutes.

## Optional later

- **Cold-outreach sending domain:** add it to the same Cloudflare account, so DNS for
  both domains (SPF, DKIM, DMARC for warmup) lives in one place.
- **Registrar transfer:** moving registration itself from Wix to Cloudflare is
  optional and not needed for any of the above. Check that Cloudflare Registrar
  supports `.ca` before trying.
