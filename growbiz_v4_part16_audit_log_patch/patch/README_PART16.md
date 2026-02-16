# GrowBiz v4 — Part 16: Audit Log + Activity Timeline

This patch adds an **immutable audit log** (who did what, when) and an **activity timeline** for change requests.

Applies on top of your current app folder:
`~/growbiz_v3_stitched_demo/app`

## What Part 16 adds
- `audit_log` table in SQLite (append-only)
- Automatic logging for:
  - login/logout
  - change-request workflow updates (status/owner/notes)
  - payment submissions (client portal)
  - admin exports (CSV/JSON)
  - registry uploads
  - user management actions (create/disable/enable)
- Admin pages:
  - `/admin/audit` (global log)
  - `/admin/cr/<id>` (request timeline + details)

---

## Apply (Termux)

### 0) Backup (recommended)
```bash
cd ~
cp -r growbiz_v3_stitched_demo/app growbiz_v3_stitched_demo/app_backup_before_part16
```

### 1) Unzip
```bash
cd ~
unzip GrowBiz_v4_Part16_Audit_Log_Patch.zip
```

### 2) Copy patch files
```bash
cp -r growbiz_v4_part16_audit_log_patch/patch/. ~/growbiz_v3_stitched_demo/app/
```

### 3) Restart
```bash
export SVDIR=$PREFIX/var/service
sv restart growbiz
sv status growbiz
```

---

## Use
- Admin audit log: `http://127.0.0.1:5700/admin/audit`
- Request timeline: open Admin → click a request ID

---

## Notes
- Audit log is append-only by design.
