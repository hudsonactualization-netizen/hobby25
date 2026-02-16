# GrowBiz v4 — Part 41 (FRESH BUILD) — User Portal "Value Dashboard" — CoreV2

Build ID: PART41-20260213-5953cbaa

Goal:
- Give users a daily reason to come back (value dashboard)
- Show what GrowBiz has done for them: invoices created, leads touched, bookings, referrals, credits, etc.
- Show upgrade CTA but hide pricing until click (matches your earlier choice)

Routes:
- GET /me
- GET /me/upgrade

Install (Termux):
cd ~
termux-storage-get ~/GrowBiz_v4_Part41_User_Portal_Value_Dashboard_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch41
unzip -o ~/GrowBiz_v4_Part41_User_Portal_Value_Dashboard_CoreV2_FRESHBUILD_20260213.zip -d ./_patch41
cp -r ./_patch41/patch/. .

python core_v2/apply_part41_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity check:
- http://127.0.0.1:5800/me
- http://127.0.0.1:5800/me/upgrade
