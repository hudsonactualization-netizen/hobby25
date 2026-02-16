# GrowBiz v3 — Part 13: Domain + HTTPS + “Real Product” URL Setup

Goal: make your GrowBiz Control Panel (Part 12) accessible on a clean branded URL like:
- `panel.growbizonline.com` (recommended)
and keep it **HTTPS-secured** with a locked admin page.

This guide covers **Render** and **Koyeb** because both support custom domains + managed TLS.

---

## 0) The simplest structure (recommended)

Use **subdomains**, not the root domain:

- `panel.yourdomain.com` → GrowBiz Control Panel (Admin + Client portals)
- (Optional) `www.yourdomain.com` → marketing site / landing page later

Why: root/apex domains (`yourdomain.com`) have tricky DNS rules. Subdomains are easier and more reliable.

---

## 1) Buy a domain (registrar)

Buy any `.com`, `.online`, `.co.ke`, etc from a registrar.
Examples:
- Namecheap shows a domain price search and promos for many TLDs. citeturn0search2turn0search5
- In Kenya, local registrar pricing varies widely (shop around). citeturn0search17

**What you need:** ability to edit DNS records.

---

## 2) Put DNS on Cloudflare (recommended)

Why Cloudflare:
- easy DNS editing
- good propagation visibility
- free basic protections

Steps:
1) Create Cloudflare account
2) “Add a site” → enter your domain
3) Cloudflare gives you **nameservers**
4) In your registrar, replace nameservers with Cloudflare’s
5) Wait for activation (sometimes 5–60 minutes, occasionally longer)

Note: CNAME rules and conflicts matter (you can’t have other records with the same name as a CNAME). citeturn0search16

---

## 3) Choose your hosting target (Render or Koyeb)

### Option A — Render custom domain
Render’s docs: add domain in dashboard → set DNS → verify. citeturn0search8
Render also manages TLS and auto-redirects HTTP→HTTPS for custom domains. citeturn0search8turn0search11

### Option B — Koyeb custom domain
Koyeb’s docs: assign domain → add DNS record → validate domain + TLS. citeturn0search0

---

## 4) DNS records you will add (subdomain approach)

You will add **one record** (usually CNAME):

### If you use Render
Example:
- Domain you want: `panel.yourdomain.com`
- Render provides: `yourservice.onrender.com`

DNS:
- Type: **CNAME**
- Name/Host: `panel`
- Target/Value: `yourservice.onrender.com`
- TTL: Auto

Render may ask you to verify and might show additional records if needed. Follow the dashboard.

Root domain (apex) note: Render recommends ALIAS/ANAME at root. citeturn0search14

### If you use Koyeb
Example:
- Domain you want: `panel.yourdomain.com`
- Koyeb provides: a target hostname for your service

DNS:
- Type: **CNAME**
- Name/Host: `panel`
- Target/Value: (the Koyeb domain target)
- TTL: Auto

Then in Koyeb you **validate** and wait for TLS provisioning. citeturn0search0

---

## 5) Cloudflare proxy setting (important)

When using custom domains to platforms that provision TLS:
- Start with **DNS only** (grey cloud) for your `panel` CNAME
- After the platform shows the domain as verified + HTTPS active, you can test enabling proxy.

Why: Cloudflare proxy / CNAME flattening can sometimes interfere with certificate validation or strict SSL setups (common in real deployments). citeturn0search7turn0search10turn0search4

If you see “Pending” for a long time on Koyeb, it’s commonly DNS or certificate provisioning. Community reports show this can happen. citeturn0search6turn0search15

---

## 6) Verify DNS from your phone (Termux)

Install DNS tools:
```bash
pkg update -y
pkg install dnsutils -y
```

Check your CNAME:
```bash
dig panel.yourdomain.com CNAME +short
```

You should see the target hostname (Render/Koyeb). If empty → DNS is not correct or not propagated.

Check HTTPS:
```bash
curl -I https://panel.yourdomain.com
```

---

## 7) “Looks like a real product” finishing touches

### A) Use a clean subdomain
- `panel.yourdomain.com` (control panel)
- `status.yourdomain.com` (later)
- `docs.yourdomain.com` (later)

### B) Branding in the app
Edit the UI title text inside:
- `templates/admin.html`
- `static/style.css`

### C) Use strong secrets (cloud)
Set on your host:
- `ADMIN_PASSWORD` (strong)
- `FLASK_SECRET_KEY` (long random)

Render automatically handles TLS. citeturn0search8turn0search11

---

## 8) Common problems and fixes

### Problem: “Domain pending” for hours
Fix checklist:
1) Confirm the DNS record exists and is correct (use `dig`)
2) Ensure it’s **DNS only** (grey cloud) on Cloudflare
3) Wait for TTL + platform verification
4) Remove conflicting records (CNAME cannot share the same name with other record types). citeturn0search16

### Problem: SSL errors (ERR_SSL_PROTOCOL_ERROR / 526 / handshake)
Usually:
- wrong DNS target
- Cloudflare proxy enabled too early
- strict SSL mismatch (Cloudflare Full (strict) needs a valid origin cert) citeturn0search7turn0search1

### Problem: Apex/root domain not working
Use `panel.` subdomain first.
Apex often needs ALIAS/ANAME or flattening. citeturn0search14

---

## 9) What you should do next (recommended order)

1) Buy a domain
2) Put DNS on Cloudflare
3) Deploy Part 12 to Render or Koyeb
4) Add `panel.yourdomain.com` in the platform dashboard
5) Add CNAME in Cloudflare (DNS only)
6) Verify + wait for HTTPS green
7) Only then consider enabling Cloudflare proxy

Next Part (Part 14): **Client-ready onboarding “Welcome Pack” + automated link message templates + SLA tiers**.
