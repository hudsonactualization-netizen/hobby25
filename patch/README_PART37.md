# GrowBiz v4 — Part 37 (FRESH BUILD) — Notifications (Email + WhatsApp) Outbox — CoreV2

Build ID: PART37-20260213-ca8d99e1

## What this adds
- notification_outbox table (SQLite) to store messages to send (email/whatsapp/internal)
- Notification sender service (best-effort):
  - Email: uses SMTP if configured; otherwise logs to console (safe default).
  - WhatsApp: generates wa.me links (no API, free).
- Admin UI to view/send/retry queued notifications.

## New Routes
- GET /admin/notifications
- GET/POST /admin/notifications/new
- POST /admin/notifications/<notif_id>/send
- POST /admin/notifications/<notif_id>/retry

## Optional SMTP settings (core_v2/data/settings.json)
Add:
"smtp": {"host":"smtp.gmail.com","port":587,"username":"you@gmail.com","password":"app_password","use_tls":true,"from_email":"GrowBiz <you@gmail.com>"}

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part37_Notifications_Email_WhatsApp_Outbox_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch37
unzip -o ~/GrowBiz_v4_Part37_Notifications_Email_WhatsApp_Outbox_CoreV2_FRESHBUILD_20260213.zip -d ./_patch37
cp -r ./_patch37/patch/. .

python core_v2/apply_part37_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity check
- http://127.0.0.1:5800/admin/notifications
