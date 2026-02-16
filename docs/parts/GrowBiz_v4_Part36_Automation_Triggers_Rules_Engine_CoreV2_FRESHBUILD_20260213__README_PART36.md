# GrowBiz v4 — Part 36 (FRESH BUILD) — CoreV2 Automation Triggers + Rules Engine

Build ID: PART36-20260213-fdc0d7a9

## What this adds
- automation_rules table (SQLite)
- rule evaluator (event_type + simple JSON conditions)
- action executor (grant credits, create document, internal notify, heavy-task placeholder)
- admin UI to create/enable/disable rules
- dispatcher helper: automation_engine.dispatch(db_path, event_type, actor_email, payload)

## New Routes
- GET /admin/automation
- GET/POST /admin/automation/new
- POST /admin/automation/<rule_id>/toggle
- POST /admin/automation/test

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part36_Automation_Triggers_Rules_Engine_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch36
unzip -o ~/GrowBiz_v4_Part36_Automation_Triggers_Rules_Engine_CoreV2_FRESHBUILD_20260213.zip -d ./_patch36
cp -r ./_patch36/patch/. .

python core_v2/apply_part36_patch.py
python core_v2/apply_part36_dashboard_link.py  # optional

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity check
- http://127.0.0.1:5800/admin/automation