# GrowBiz v4 — Part 40 (FRESH BUILD) — Admin Pricing + Config Panel (CoreV2)

Build ID: PART40-20260213-c506cdd0

Adds:
- system_config table (SQLite) for dynamic settings
- Admin UI to edit plan prices + feature toggles
- Settings are read from DB (no hardcoded values in templates)

Routes:
- GET  /admin/config
- POST /admin/config/save

Install (Termux):
cd ~
termux-storage-get ~/GrowBiz_v4_Part40_Admin_Control_Pricing_Config_CoreV2_FRESHBUILD_20260213_v2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch40
unzip -o ~/GrowBiz_v4_Part40_Admin_Control_Pricing_Config_CoreV2_FRESHBUILD_20260213_v2.zip -d ./_patch40
cp -r ./_patch40/patch/. .

python core_v2/apply_part40_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity check:
http://127.0.0.1:5800/admin/config
