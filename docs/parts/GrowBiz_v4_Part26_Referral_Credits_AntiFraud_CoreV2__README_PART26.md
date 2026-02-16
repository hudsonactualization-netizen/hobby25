# Part 26 — Referrals + Credits + Anti-fraud Guardrails (core_v2)

Adds:
- Referral signup capture: /ref/<code>
- Referral dashboard (user view): /referrals
- Admin referrals table: /admin/referrals
- Credits wallet (renewable monthly/weekly): stored in DB
- Basic anti-fraud guardrails:
  - IP+UA hash logged per signup
  - Rate limits per IP hash
  - One reward per referred email
  - Optional "upgrade reward" trigger stub

This is still "solo-founder grade" (no full auth). We'll connect to auth/roles later.

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part26_Referral_Credits_AntiFraud_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p "$TMPDIR/growbiz_part26"
unzip -o ~/GrowBiz_v4_Part26_Referral_Credits_AntiFraud_CoreV2.zip -d "$TMPDIR/growbiz_part26"
cp -r "$TMPDIR/growbiz_part26/patch/." .

pkill -f "core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity checks
- http://127.0.0.1:5800/referrals
- http://127.0.0.1:5800/ref/DEMO123
- http://127.0.0.1:5800/admin/referrals
- http://127.0.0.1:5800/__routes (should include /ref/*)
