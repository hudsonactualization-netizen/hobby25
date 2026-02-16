# GrowBiz v4 — Part 58 (FRESH BUILD)
# AI Business Insights Advisor — CoreV2
Build ID: PART58-20260213-c5ec2bdb

What this part adds:
- AI-style Business Insights engine (rule-based intelligent suggestions)
- Personalized recommendations based on:
    - Lead count
    - Invoice count
    - Booking count
    - Trial status
- Admin insights dashboard
- User insights dashboard card

New routes:
- GET  /insights
- GET  /admin/insights
- GET  /__insights_debug

Install:

cd ~
termux-storage-get ~/GrowBiz_v4_Part58_AI_Business_Insights_Advisor_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch58
unzip -o ~/GrowBiz_v4_Part58_AI_Business_Insights_Advisor_CoreV2_FRESHBUILD_20260213.zip -d ./_patch58
cp -r ./_patch58/patch/. .

python core_v2/apply_part58_insights.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -s http://127.0.0.1:5800/__insights_debug
