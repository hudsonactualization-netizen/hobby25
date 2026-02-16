# GrowBiz v4 Unified Installer (Stable) — Auth + Admin + Audit + Workflow + Payments + Subscriptions

This installer replaces patch-chains with ONE unified app.py that includes:
- Login/Auth (admin/staff)
- /admin dashboard
- /admin/audit
- /admin/config
- /admin/subscriptions
- Client portals: /c/<token>, /p/<token>, /s/<token>
- Workflow/SLA: /admin/cr/<id>, /admin/cr/update
- Payments export CSV: /admin/export_payments_csv

It is designed to be robust even if tables/columns are missing:
- init_db() creates required tables
- ensure_columns() adds missing columns safely
- No dependency on sqlite3 CLI

## Install (Termux)
```bash
cd ~
cp -r growbiz_v3_stitched_demo/app growbiz_v3_stitched_demo/app_backup_before_unified_v4

termux-storage-get ~/GrowBiz_v4_UNIFIED_Installer.zip
cd ~
unzip -o GrowBiz_v4_UNIFIED_Installer.zip
cp -r growbiz_v4_unified_installer/patch/. ~/growbiz_v3_stitched_demo/app/

# restart service (if you use termux-services)
export SVDIR=$PREFIX/var/service
sv restart growbiz
sv status growbiz
```

If you are NOT using sv, run:
```bash
cd ~/growbiz_v3_stitched_demo/app
python app.py
```

## URLs
- Login: http://127.0.0.1:5700/login
- Admin: http://127.0.0.1:5700/admin
- Audit: http://127.0.0.1:5700/admin/audit
- Config: http://127.0.0.1:5700/admin/config
- Subscriptions: http://127.0.0.1:5700/admin/subscriptions
- Client: /c/<token> , /p/<token> , /s/<token>

## Create/Reset admin user (optional)
If you already have create_admin_user.py in your app folder, keep using it.
This installer DOES NOT overwrite it.
