# Part 27 — Payments v1 (Manual-first, Automation-ready) — core_v2

This part adds a **Payments module** to core_v2 so you can:
- Configure pricing (plans/packages) from an admin page (writes `core_v2/data/settings.json`)
- Show a public "Pay Now" instructions page (M-Pesa / phone number)
- Accept a **payment proof** submission (transaction code + amount + email)
- Let admin **approve/decline** proofs
- Link invoices to payment instructions

✅ No Stripe keys, no paid APIs. This is the "Kenya-friendly" manual-first path.

---

## Install (Termux)

```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part27_Payments_v1_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch27
unzip -o ~/GrowBiz_v4_Part27_Payments_v1_CoreV2.zip -d ./_patch27
cp -r ./_patch27/patch/. .

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

---

## Admin token (simple gate)

This part adds an `admin_token` to settings. Admin URLs require: `?token=YOURTOKEN`

Default token if not set: `ADMIN12345`

You can change it in:
- Admin → Settings → Pricing

---

## Quick sanity links (core_v2 is on port 5800)

Public:
- http://127.0.0.1:5800/pay
- http://127.0.0.1:5800/pay/submit

Admin (add `?token=ADMIN12345` unless you changed it):
- http://127.0.0.1:5800/admin/payments?token=ADMIN12345
- http://127.0.0.1:5800/admin/settings/pricing?token=ADMIN12345

Route dump:
- http://127.0.0.1:5800/__routes

---

## Notes
- Approval is manual now: admin marks a proof as `approved`.
- Part 28 will introduce entitlements/credits and auto-unlock after approval.
