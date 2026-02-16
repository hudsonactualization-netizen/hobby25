# GrowBiz v4 — Part 32 (FRESH BUILD) — CoreV2 Automation Router + Dispatcher

Build ID: PART32-20260213-b36098c1

Adds a **single unified automation entrypoint** so GrowBiz can deliver many digital services/products
in a consistent way, without manual handling of each request.

## What it adds
### Routes
- `POST /automations/run`  (API endpoint, JSON)
- `GET  /automations/new`  (simple web form)
- `GET  /admin/automations` (admin list)

### Core behavior
- Validates requester (logged in user OR admin session)
- Applies guardrails (credit-check hook)
- Dispatches tasks:
  - light tasks run immediately (return output)
  - heavy tasks enqueue into the jobs queue

### Automation types included (starter set)
- `invoice_pdf`
- `lead_outreach_plan`
- `starter_site_generate` (heavy → queued)
- `data_to_doc`

Extend by adding handlers in:
- `core_v2/services/automation_dispatcher.py`

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part32_Automation_Router_Dispatcher_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch32
unzip -o ~/GrowBiz_v4_Part32_Automation_Router_Dispatcher_CoreV2_FRESHBUILD_20260213.zip -d ./_patch32
cp -r ./_patch32/patch/. .

python core_v2/apply_part32_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity checks
- http://127.0.0.1:5800/automations/new
- http://127.0.0.1:5800/admin/automations
- `curl -s http://127.0.0.1:5800/__routes | grep automations`

## Notes
- Heavy tasks require the queue (Part 31).