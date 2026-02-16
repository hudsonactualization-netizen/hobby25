# GrowBiz v3 – Part 03: Template Pack + Site Skeleton (biz-onepage)

This is a **production-ready** static website template used by the GrowBiz Factory.

## What you can do immediately
- Edit `content.json` and open `index.html` in your browser.
- Deploy to **Vercel/Netlify** without any build steps.

## Files
- `index.html` – single-page site
- `assets/style.css` – mobile-first styling
- `assets/app.js` – loads `content.json` and renders content
- `content.json` – **edit this** for each client
- `growbiz.config.json` – template metadata (used by automation later)

## How to customize (per client)
1) Open `content.json`
2) Replace:
   - `business_name`, `tagline`, `about`, `services`
   - `primary_cta.value` (WhatsApp number)
   - `hours`, `address`
   - social links (optional)
   - `mode` = `client-owned` or `growbiz-managed`
3) Save and refresh the page.

## Deploy (fast)
### Vercel
- Create a new Vercel project
- Import the folder (or push to GitHub)
- Framework: **Other**
- Output: default (static)
- Deploy

### Netlify
- Drag-and-drop the folder into Netlify
- Or connect a GitHub repo and deploy

## Policy footer (important)
- If `mode = client-owned`, the footer shows the client-owned policy note.
- If `mode = growbiz-managed`, it shows the maintenance/hosting policy note.

## How this connects to Part 01 & Part 02
- From the Registry (`Sites.template`), choose `biz-onepage`
- From Onboarding, map business content into `content.json`

## Next Part (Part 04)
**Factory CLI v3 (Minimal)** – a command-line tool that:
- reads a client record (from the Registry export)
- generates a client site folder from this template
- sets content automatically
