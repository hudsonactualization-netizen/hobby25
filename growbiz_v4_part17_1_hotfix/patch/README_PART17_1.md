# GrowBiz v4 — Part 17.1 Hotfix: Restore Audit + Client Subscription Link

This hotfix fixes two issues after Part 17:
1) `/admin/audit` not opening (missing route/template after overwrite)
2) `/s/<token>` subscription portal returning Not Found (usually caused by config/client list issues)

What it does:
- Restores `/admin/audit` route + `admin_audit.html`
- Keeps Part 17 subscriptions functionality
- Restores `get_client()` behavior and shows clear 404 if token not in config
- Adds a simple `/admin/config` page to verify loaded clients/tokens quickly

Apply on top of your current app folder:
`~/growbiz_v3_stitched_demo/app`

## Apply (Termux)
```bash
cd ~
cp -r growbiz_v3_stitched_demo/app growbiz_v3_stitched_demo/app_backup_before_part17_1
termux-storage-get ~/GrowBiz_v4_Part17_1_Hotfix_Audit_Subscription.zip
cd ~
unzip GrowBiz_v4_Part17_1_Hotfix_Audit_Subscription.zip
cp -r growbiz_v4_part17_1_hotfix/patch/. ~/growbiz_v3_stitched_demo/app/
export SVDIR=$PREFIX/var/service
sv restart growbiz
sv status growbiz
```

## After restart
- Audit: `http://127.0.0.1:5700/admin/audit`
- Config check: `http://127.0.0.1:5700/admin/config`
- Subscription portal: `http://127.0.0.1:5700/s/YOUR_TOKEN`
