# GrowBiz v4 — Part 51 (FRESH BUILD) — Onboarding Wizard + Business Profile (CoreV2)
Build ID: PART51-20260213-e302664f

Goal
After signup/login, guide a user through a simple onboarding flow to capture:
- Business name
- WhatsApp number (or link)
- Category/industry
- Primary goal (website, leads, invoices, etc.)

Stores it in CoreV2 DB and shows it on the dashboard.

New routes (CoreV2 :5800)
- GET/POST /onboarding
- GET      /me/business
- POST     /me/business (edit/save)
- GET      /api/me/business (JSON)

Install
cd ~
termux-storage-get ~/GrowBiz_v4_Part51_Onboarding_Wizard_Business_Profile_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch51
unzip -o ~/GrowBiz_v4_Part51_Onboarding_Wizard_Business_Profile_CoreV2_FRESHBUILD_20260213.zip -d ./_patch51
cp -r ./_patch51/patch/. .

python core_v2/migrations/part51_business_profile_migrate.py
python core_v2/apply_part51_onboarding.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity checks
- Signup/login -> visit /onboarding
- After save, dashboard should show business_name
- http://127.0.0.1:5800/me/business
