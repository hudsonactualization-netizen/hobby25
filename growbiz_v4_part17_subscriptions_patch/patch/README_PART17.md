# GrowBiz v4 — Part 17: Subscriptions + Recurring Revenue (Lite)

Adds:
- Client subscription portal: `/s/<token>`
- Admin subscription management: create/activate/cancel, mark paid (auto next due)
- Subscription renewal payments create rows in Payments DB (type=subscription)

Applies on top of:
`~/growbiz_v3_stitched_demo/app`

## Apply (Termux)
```bash
cd ~
cp -r growbiz_v3_stitched_demo/app growbiz_v3_stitched_demo/app_backup_before_part17
termux-storage-get ~/GrowBiz_v4_Part17_Subscriptions_Patch.zip
cd ~
unzip GrowBiz_v4_Part17_Subscriptions_Patch.zip
cp -r growbiz_v4_part17_subscriptions_patch/patch/. ~/growbiz_v3_stitched_demo/app/
export SVDIR=$PREFIX/var/service
sv restart growbiz
sv status growbiz
```

## Use
- Admin: `http://127.0.0.1:5700/admin/subscriptions`
- Client: `http://127.0.0.1:5700/s/<token>`
