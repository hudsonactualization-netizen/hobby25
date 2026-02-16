# GrowBiz v4 — Part 56 (FRESH BUILD) — Site Forms → Webhooks → Inbox — CoreV2
Build ID: PART56-20260213-90d39f9e

Why this part exists
Your client websites are **static**. This part lets those static sites still "feel dynamic" by sending:
- Contact messages
- Booking requests
- "Order now / Request quote" forms

…into GrowBiz CoreV2 as a reliable inbox + (optional) automation triggers.

New routes (:5800)
Public
- POST /w/<site_slug>/contact
- POST /w/<site_slug>/order
- GET  /w/<site_slug>/thanks

Staff
- GET  /admin/forms
- GET  /admin/forms/<id>
- POST /admin/forms/<id>/status

Install (Termux)
cd ~
termux-storage-get ~/GrowBiz_v4_Part56_Site_Forms_Webhooks_Inbox_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch56
unzip -o ~/GrowBiz_v4_Part56_Site_Forms_Webhooks_Inbox_CoreV2_FRESHBUILD_20260213.zip -d ./_patch56
cp -r ./_patch56/patch/. .

python core_v2/migrations/part56_siteforms_migrate.py
python core_v2/apply_part56_siteforms.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity
curl -s http://127.0.0.1:5800/__routes | grep -E 'admin/forms|/w/.*/contact|/w/.*/order|/thanks'
