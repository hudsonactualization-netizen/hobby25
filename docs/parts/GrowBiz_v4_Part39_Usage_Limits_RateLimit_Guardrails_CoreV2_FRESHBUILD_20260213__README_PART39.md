# GrowBiz v4 — Part 39 (FRESH BUILD)
Usage Limits + Rate Limiting + Guardrails — CoreV2

Build ID: PART39-20260213-00fd3f62

Adds:
- Simple per-user daily usage limits
- Lightweight rate limiter (IP-based, in-memory)
- Guardrail middleware decorator
- Admin override flag in DB

Routes impact:
Protect high-cost routes with @enforce_limits("feature_key")

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part39_Usage_Limits_RateLimit_Guardrails_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch39
unzip -o ~/GrowBiz_v4_Part39_Usage_Limits_RateLimit_Guardrails_CoreV2_FRESHBUILD_20260213.zip -d ./_patch39
cp -r ./_patch39/patch/. .

python core_v2/apply_part39_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
