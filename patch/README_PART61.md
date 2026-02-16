# GrowBiz v4 — Part 61 (FRESH BUILD)
# White-label + Agency Mode — CoreV2
Build ID: PART61-20260213-b8cffe6e

Adds:
- Global branding settings (brand name, logo URL, accent color)
- White-label toggle (hide watermark)
- Admin UI to edit branding
- Public /brand.css endpoint for dynamic CSS variables

Routes:
- GET/POST /admin/brand
- GET      /brand.css

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part61_WhiteLabel_Agency_Mode_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch61
unzip -o ~/GrowBiz_v4_Part61_WhiteLabel_Agency_Mode_CoreV2_FRESHBUILD_20260213.zip -d ./_patch61
cp -r ./_patch61/patch/. .

python core_v2/migrations/part61_brand_migrate.py
python core_v2/apply_part61_branding.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
