# Part 26 — Referrals + Credits + Anti-fraud (core_v2) — FIXED BUILD

This FIXED build adds ONLY the referral module + DB additions + small nav/dashboard tweaks.
(It will NOT overwrite your leads/invoices/booking modules.)

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part26_Referral_Credits_AntiFraud_CoreV2_FIXED.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p "$TMPDIR/growbiz_part26"
unzip -o ~/GrowBiz_v4_Part26_Referral_Credits_AntiFraud_CoreV2_FIXED.zip -d "$TMPDIR/growbiz_part26"
cp -r "$TMPDIR/growbiz_part26/patch/." .

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity checks
- http://127.0.0.1:5800/__routes  (must show /referrals and /ref/<code> and /admin/referrals)
- http://127.0.0.1:5800/referrals
- http://127.0.0.1:5800/ref/DEMO123
- http://127.0.0.1:5800/admin/referrals
