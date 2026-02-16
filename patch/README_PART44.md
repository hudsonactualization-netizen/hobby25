# GrowBiz v4 — Part 44 (FRESH BUILD) — Tenant Scoping + Data Isolation (CoreV2)

Build ID: PART44-20260213-6f49dc35

This part enforces **multi-tenant data isolation** by scoping key modules to the current `workspace_id`.

Depends on:
- Part 42 (workspace_id in session)

What changes:
- Adds `workspace_id` columns (if missing) for: invoices, leads, bookings
- Scopes list + create flows to `workspace_id` by patching module routes (no manual edits)

Install (Termux):
cd ~
termux-storage-get ~/GrowBiz_v4_Part44_Tenant_Scoping_Data_Isolation_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch44
unzip -o ~/GrowBiz_v4_Part44_Tenant_Scoping_Data_Isolation_CoreV2_FRESHBUILD_20260213.zip -d ./_patch44
cp -r ./_patch44/patch/. .

python core_v2/migrations/part44_migrate_workspace_scope.py
python core_v2/apply_part44_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity checks:
- http://127.0.0.1:5800/__whoami (from Part 43 if installed) OR check /workspace (Part42)
- Create an invoice, lead, booking
- Log in as another user -> they should NOT see those records
