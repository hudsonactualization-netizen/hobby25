# GrowBiz v4 — Part 67 (FRESH BUILD)
# True Async Worker + Retries + Dead-letter Queue — CoreV2
Build ID: PART67-20260213-840284fc

Adds:
- SQLite-backed job queue (jobs + events)
- Worker runner: `python -m core_v2.worker`
- Admin UI: /admin/jobs (+ retry/cancel/run_once + enqueue demo)

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part67_Async_Worker_Retry_Deadletter_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch67
unzip -o ~/GrowBiz_v4_Part67_Async_Worker_Retry_Deadletter_CoreV2_FRESHBUILD_20260213.zip -d ./_patch67
cp -r ./_patch67/patch/. .

python core_v2/migrations/part67_jobs_migrate.py
python core_v2/apply_part67_worker_ui.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Run worker:
python -m core_v2.worker
