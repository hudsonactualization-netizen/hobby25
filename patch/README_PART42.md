# GrowBiz v4 — Part 42 (FRESH BUILD) — Multi‑Tenant Workspace Engine (CoreV2)

Build ID: PART42-20260213-6f981303

This part is designed to be **fully working** and **safe to install** on top of your existing CoreV2,
without requiring manual edits.

## What you get (working now)
- A real `workspaces` + `user_workspaces` data model (SQLite)
- Automatic workspace provisioning for any logged-in user (no login code edits needed)
- Session + request context that always has a `workspace_id`
- New pages:
  - /workspace (user workspace dashboard)
  - /admin/workspaces (admin listing)
- Foundation functions for future parts to enforce tenant scoping across invoices/leads/etc.

## Routes added
- GET /workspace
- GET /admin/workspaces

## Install (Termux)
cd ~
termux-storage-get ~/GrowBiz_v4_Part42_MultiTenant_Workspace_Engine_CoreV2_FRESHBUILD_20260213_v2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch42
unzip -o ~/GrowBiz_v4_Part42_MultiTenant_Workspace_Engine_CoreV2_FRESHBUILD_20260213_v2.zip -d ./_patch42
cp -r ./_patch42/patch/. .

python core_v2/apply_part42_patch.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

## Sanity checks
- http://127.0.0.1:5800/__routes
- http://127.0.0.1:5800/workspace
- http://127.0.0.1:5800/admin/workspaces

Expected:
- /workspace loads after login
- /admin/workspaces loads for admin users
