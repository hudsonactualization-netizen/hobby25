# GrowBiz v4 — Part 46 (FRESH BUILD) — Observability: Logs + Health + Status (CoreV2)

Build ID: PART46-20260213-185b099e

What you get:
- Structured request logging (request_id, method, path, status, ms)
- Error handlers for 404/500 with nicer pages
- Health endpoint (ensures not only app alive, but DB accessible)
- Status endpoint with version/build + environment info
- Admin log viewer (last N lines) in-browser

New routes:
- GET /healthz        (strong health check)
- GET /status         (build + env info)
- GET /admin/logs     (admin log tail view)
- GET /admin/logs/raw (admin log tail JSON)

Install (Termux):
cd ~
termux-storage-get ~/GrowBiz_v4_Part46_Observability_Logs_Health_Status_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch46
unzip -o ~/GrowBiz_v4_Part46_Observability_Logs_Health_Status_CoreV2_FRESHBUILD_20260213.zip -d ./_patch46
cp -r ./_patch46/patch/. .

python core_v2/apply_part46_observability.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
