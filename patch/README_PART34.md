# GrowBiz v4 — Part 34 (FRESH BUILD v3) — CoreV2 System Intelligence + Analytics

Build ID: PART34-20260213-3977e469

Adds an analytics module with an event log + derived KPIs (SQLite only).

## New Routes
- GET /analytics (summary dashboard)
- GET /analytics/events (recent events)
- GET /analytics/kpis (derived KPIs)
- GET /analytics/export.json (admin only)

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part34_System_Intelligence_Analytics_CoreV2_FRESHBUILD_20260213_v3.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch34
unzip -o ~/GrowBiz_v4_Part34_System_Intelligence_Analytics_CoreV2_FRESHBUILD_20260213_v3.zip -d ./_patch34
cp -r ./_patch34/patch/. .

python core_v2/apply_part34_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity checks
- http://127.0.0.1:5800/analytics
- http://127.0.0.1:5800/analytics/events
- http://127.0.0.1:5800/analytics/kpis

## Notes
- This module will show data only if other modules emit events. It ships with a safe fallback: it will still render with zeros.
- You can later wire event emission into modules (invoices, leads, docs, referrals, payments) by calling analytics_engine.log_event(...).