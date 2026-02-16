# GrowBiz v4 — Part 66 (FRESH BUILD)
# Client Self-Serve Portal (Unified) — CoreV2
Build ID: PART66-20260213-07fdc4d0

Adds a simple self-serve portal that pulls together the "daily tool" modules:
- Invoices
- Booking
- Leads CRM
- Website generator & publish actions (links)
- Referrals & credits (links)
- Upgrade CTA hooks (for later plan enforcement)

New routes:
- GET  /portal
- GET  /portal/quickstart
- GET  /portal/tools

Notes:
- This is UI aggregation; it doesn't replace RBAC/tenant scoping (those come from Parts 42–44 etc).
- Uses existing base.html.

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part66_Client_SelfServe_Portal_Unified_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch66
unzip -o ~/GrowBiz_v4_Part66_Client_SelfServe_Portal_Unified_CoreV2_FRESHBUILD_20260213.zip -d ./_patch66
cp -r ./_patch66/patch/. .

python core_v2/apply_part66_portal.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -i http://127.0.0.1:5800/portal | head
