# DNS Templates (Copy/Paste)

## Subdomain → Render
Record:
- Type: CNAME
- Name: panel
- Target: <YOUR_SERVICE>.onrender.com
- Proxy: DNS only (start)

## Subdomain → Koyeb
Record:
- Type: CNAME
- Name: panel
- Target: <YOUR_KOYEB_TARGET_HOSTNAME>
- Proxy: DNS only (start)

## Root/apex domain notes
Many DNS providers do NOT allow a CNAME at root (`@`) by spec.
Platforms often want:
- ANAME / ALIAS (preferred if your DNS supports it)
- or Cloudflare flattening (advanced; do later)

Render’s DNS provider guide references ALIAS/ANAME for root. citeturn0search14
