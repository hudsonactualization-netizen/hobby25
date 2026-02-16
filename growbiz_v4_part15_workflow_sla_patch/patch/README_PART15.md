# GrowBiz v4 — Part 15: Workflow + SLA Timers (Change Requests)

This is an **upgrade patch** applied on top of your existing GrowBiz app:
`~/growbiz_v3_stitched_demo/app`

## What Part 15 adds
- Change request workflow statuses:
  `new → triage → quoted → approved → in_progress → delivered → closed`
- SLA timers (defaults):
  - triage: 24h
  - quote: 48h
  - delivery: 3 days
- Due date + overdue flags per request
- Admin actions:
  - change status
  - assign an owner
  - internal notes

> Client change request portal remains the same — it now creates requests with status **new** + due date.

---

## Apply (Termux)

### 0) Backup (recommended)
```bash
cd ~
cp -r growbiz_v3_stitched_demo/app growbiz_v3_stitched_demo/app_backup_before_part15
```

### 1) Unzip
```bash
cd ~
unzip GrowBiz_v4_Part15_Workflow_SLA_Patch.zip
```

### 2) Copy patch files into your app
```bash
cp -r growbiz_v4_part15_workflow_sla_patch/patch/* ~/growbiz_v3_stitched_demo/app/
```

### 3) Restart
If you use Termux services:
```bash
export SVDIR=$PREFIX/var/service
sv restart growbiz
sv status growbiz
```

---

## Use
1) Login: `http://127.0.0.1:5700/login`
2) Admin: `http://127.0.0.1:5700/admin`
3) In **Live Change Requests (DB)**, each row now shows:
   - status
   - due
   - overdue badge
   - owner
   - internal notes
   - an **Update** form for status/owner/notes

---

## Notes
- Existing requests are migrated automatically (new columns are added in SQLite if missing).
- Due dates for older rows are calculated when they are updated (or you can leave them as blank).
