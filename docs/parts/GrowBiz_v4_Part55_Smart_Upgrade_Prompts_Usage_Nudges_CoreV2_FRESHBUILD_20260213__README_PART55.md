# GrowBiz v4 — Part 55 (FRESH BUILD) — Smart Upgrade Prompts (Usage Nudges) — CoreV2
Build ID: PART55-20260213-0ca85761

Goal
Value-first upgrade prompts:
- Track usage counters (docs, leads, sites)
- Compare against current plan limits (Part 53 plans.limits_json)
- Show a small banner nudge when user is near/over limit
- Allow dismiss for 24h (per nudge key)
- Admin page to inspect recent nudge events

New routes (:5800)
- GET  /__nudges                 (debug: list active nudges for current session user)
- POST /nudges/dismiss/<key>     (dismiss a specific nudge key)
- GET  /admin/nudges             (staff+) view nudge events

Install (Termux)
cd ~
termux-storage-get ~/GrowBiz_v4_Part55_Smart_Upgrade_Prompts_Usage_Nudges_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch55
unzip -o ~/GrowBiz_v4_Part55_Smart_Upgrade_Prompts_Usage_Nudges_CoreV2_FRESHBUILD_20260213.zip -d ./_patch55
cp -r ./_patch55/patch/. .

python core_v2/migrations/part55_nudges_migrate.py
python core_v2/apply_part55_nudges.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
