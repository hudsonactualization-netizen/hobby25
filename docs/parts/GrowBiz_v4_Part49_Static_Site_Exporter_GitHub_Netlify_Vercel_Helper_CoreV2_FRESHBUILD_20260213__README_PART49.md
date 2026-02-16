# GrowBiz v4 — Part 49 (FRESH BUILD) — Static Site Exporter (CoreV2)
Build ID: PART49-20260213-cbaf3f62

Goal
Let you export any generated client site (from `data/generated_sites/<slug>/`) into a **deploy-ready ZIP**,
plus a small **deploy manifest** you can use for:
- GitHub Pages
- Netlify
- Vercel

This DOES NOT create accounts for users (not possible / not safe / violates most ToS).
Instead, it makes exporting + deploying *one-click easy* once they have an account,
and prevents your GrowBiz hosting from becoming the single point of failure.

What this adds
- Admin UI to:
  - See generated sites
  - Create export job
  - Download export ZIP
- Export jobs table in CoreV2 settings DB
- Local folder: `core_v2/data/exports/`

New routes (CoreV2 :5800)
- GET  /admin/exports
- POST /admin/exports/new
- GET  /admin/exports/<job_id>
- GET  /admin/exports/<job_id>/download

Install (Termux)
cd ~
termux-storage-get ~/GrowBiz_v4_Part49_Static_Site_Exporter_GitHub_Netlify_Vercel_Helper_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch49
unzip -o ~/GrowBiz_v4_Part49_Static_Site_Exporter_GitHub_Netlify_Vercel_Helper_CoreV2_FRESHBUILD_20260213.zip -d ./_patch49
cp -r ./_patch49/patch/. .

python core_v2/migrations/part49_exports_migrate.py
python core_v2/apply_part49_exports.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity checks
- http://127.0.0.1:5800/admin/exports
- Create an export -> download ZIP

Notes (free-only reality)
- Netlify/Vercel/GitHub Pages require the user (or you) to have an account to deploy.
- This part ensures the client site can be hosted **independently of your laptop**, once deployed.
