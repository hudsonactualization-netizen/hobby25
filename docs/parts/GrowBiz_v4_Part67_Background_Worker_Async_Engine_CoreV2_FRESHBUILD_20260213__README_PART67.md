# GrowBiz v4 — Part 67 (FRESH BUILD)
# Real Background Worker (Async Engine + Retries + Night Window)
Build ID: PART67-20260213-dbb4ddbe

What this adds:
- Task queue table: tasks_async
- Worker script: core_v2/worker.py
- Retry logic with exponential backoff
- Night window enforcement using policies (from Part 62):
  - maintenance_window_start / maintenance_window_end (HH:MM)
  - worker will only run heavy tasks inside the window if task.kind is heavy=true
- Admin UI:
  - /admin/tasks  (view + requeue + cancel)
- API hooks for enqueueing tasks from existing modules:
  - core_v2/services/async_tasks.py : enqueue_task(kind, payload, heavy=True/False)

New routes:
- GET  /admin/tasks
- POST /admin/tasks/<task_id>/requeue
- POST /admin/tasks/<task_id>/cancel

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part67_Background_Worker_Async_Engine_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch67
unzip -o ~/GrowBiz_v4_Part67_Background_Worker_Async_Engine_CoreV2_FRESHBUILD_20260213.zip -d ./_patch67
cp -r ./_patch67/patch/. .

python core_v2/migrations/part67_async_tasks_migrate.py
python core_v2/apply_part67_async_worker.py

# Run worker (in a separate session):
python core_v2/worker.py

# Restart app:
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -i http://127.0.0.1:5800/admin/tasks | head
