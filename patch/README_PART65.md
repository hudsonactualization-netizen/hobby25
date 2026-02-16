# GrowBiz v4 — Part 65 (FRESH BUILD)
# Offline Mode + Local Sync + Export Pack — CoreV2
Build ID: PART65-20260213-f62ec581

Goal:
When the server is on a laptop/phone and sometimes offline, users (and you) still need continuity.
This part adds:
- Offline banner logic (simple: detect policy maintenance window + show message)
- Export pack generator (zip of user docs + invoices PDFs + leads CSV + settings JSON)
- "Sync queue" stub: records outbound sync intents (for later VPS migration)

New routes:
- GET  /admin/export_pack
- POST /admin/export_pack
- GET  /admin/sync_queue

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part65_Offline_Mode_LocalSync_ExportPack_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch65
unzip -o ~/GrowBiz_v4_Part65_Offline_Mode_LocalSync_ExportPack_CoreV2_FRESHBUILD_20260213.zip -d ./_patch65
cp -r ./_patch65/patch/. .

python core_v2/migrations/part65_sync_export_migrate.py
python core_v2/apply_part65_offline_sync_export.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -i http://127.0.0.1:5800/admin/sync_queue | head
