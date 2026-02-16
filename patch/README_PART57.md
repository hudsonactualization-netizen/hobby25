# GrowBiz v4 — Part 57 (FRESH BUILD)
# Trial Engine + Expiration Automation — CoreV2
Build ID: PART57-20260213-61fc2b4b

What this part adds:
- Trial period logic (default 14 days)
- Automatic subscription state transition:
    trial → active
    trial → expired
- Expiration enforcement hook
- Admin trial reset tool

New routes:
- GET  /admin/trials
- POST /admin/trials/<email>/reset
- GET  /__trial_check (debug)

Install:

cd ~
termux-storage-get ~/GrowBiz_v4_Part57_Trial_Engine_Expiration_Automation_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch57
unzip -o ~/GrowBiz_v4_Part57_Trial_Engine_Expiration_Automation_CoreV2_FRESHBUILD_20260213.zip -d ./_patch57
cp -r ./_patch57/patch/. .

python core_v2/migrations/part57_trial_migrate.py
python core_v2/apply_part57_trial.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -s http://127.0.0.1:5800/__trial_check
