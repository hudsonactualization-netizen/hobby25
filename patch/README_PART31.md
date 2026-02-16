# Part 31 — Heavy Tasks Queue + Worker + Night-Mode Scheduler (core_v2)

This part adds the “infrastructure spine” so GrowBiz can run:
- **Heavy tasks** (publishing, backups, large generations) asynchronously
- A **worker** that processes queued jobs
- **Night-mode windows** to run disruptive/CPU-heavy work during off-peak hours

✅ Works on free path (laptop/phone as server).  
✅ Plays nicely with future VPS (same worker model).

---

## Install (Termux)

```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part31_Heavy_Tasks_Queue_Worker_NightMode_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch31
unzip -o ~/GrowBiz_v4_Part31_Heavy_Tasks_Queue_Worker_NightMode_CoreV2.zip -d ./_patch31
cp -r ./_patch31/patch/. .

# apply db patch (safe)
cd core_v2
python apply_part31_db_patch.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
cd ..
python -m core_v2.app_v2
```

---

## Quick sanity links (CoreV2 on 5800)

Admin (admin role OR `?token=ADMIN12345`):
- http://127.0.0.1:5800/admin/jobs
- http://127.0.0.1:5800/admin/jobs/new
- http://127.0.0.1:5800/admin/jobs/run-once   (runs worker once via HTTP)

Route dump:
- http://127.0.0.1:5800/__routes

---

## Run the Worker

### Option A (manual run in a terminal)
```sh
cd ~/growbiz_v3_stitched_demo/app
python core_v2/worker.py --loop
```

### Option B (run ONE iteration)
```sh
python core_v2/worker.py --once
```

---

## Night mode windows (maintenance window)

Edit `core_v2/data/settings.json` (or via future admin UI) keys:

```json
"maintenance_window": {
  "enabled": true,
  "start_local": "23:30",
  "end_local": "05:00"
}
```

Behavior:
- If enabled, the worker **will only execute heavy jobs** inside the window.
- Lightweight jobs can be configured to run anytime.

---

## Included job types (starter)
- `backup_db` — copies core DB to `core_v2/data/backups/`
- `publish_site` — placeholder hook (Part 32 will connect this to the GrowBiz publishing engine)
- `generate_asset` — placeholder hook for future generation tasks

Part 32 will connect the worker to:
- v3/v4 publishing engine
- catalog/image pipelines
- PDF doc factory

