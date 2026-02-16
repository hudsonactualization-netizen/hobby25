# GrowBiz v4 — Part 59 (FRESH BUILD)
# Production Hardening + System Guardrails — CoreV2
Build ID: PART59-20260213-c5b3ed79

What this part adds:
- Global request rate limiting middleware
- Basic security headers (CSP, XSS, Frame guard)
- Centralized error handler (no stack traces exposed)
- Maintenance mode toggle
- Health status endpoint enhancement
- Environment mode switch (dev / prod)

New routes:
- GET  /__health_full
- POST /admin/system/maintenance/on
- POST /admin/system/maintenance/off

Install:

cd ~
termux-storage-get ~/GrowBiz_v4_Part59_Production_Hardening_Guardrails_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch59
unzip -o ~/GrowBiz_v4_Part59_Production_Hardening_Guardrails_CoreV2_FRESHBUILD_20260213.zip -d ./_patch59
cp -r ./_patch59/patch/. .

python core_v2/apply_part59_hardening.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -s http://127.0.0.1:5800/__health_full
