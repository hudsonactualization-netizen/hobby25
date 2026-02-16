# GrowBiz v4 — Part 53 (FRESH BUILD) — Billing + Subscriptions v2 (CoreV2)
Build ID: PART53-20260213-7dac33b5

Goal
Add a lightweight billing/subscription layer (no external payment gateway required yet):
- Plans stored in DB (free, starter, pro) editable by admin
- Subscription state machine: trial -> active -> grace -> suspended
- Upgrade flow UI (select plan, request upgrade)
- Admin billing page: set a user's plan/status manually (for Mpesa/manual payments)

New routes (:5800)
- GET  /billing                 (user)
- POST /billing/upgrade         (user creates upgrade request)
- GET  /admin/billing           (staff+)
- POST /admin/billing/set       (admin sets plan/status)
- GET  /admin/plans             (staff+)
- POST /admin/plans/save        (admin edits plan pricing/limits)

DB
- plans
- subscriptions
- billing_events (audit trail)
- upgrade_requests

Install
cd ~
termux-storage-get ~/GrowBiz_v4_Part53_Billing_Subscriptions_v2_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch53
unzip -o ~/GrowBiz_v4_Part53_Billing_Subscriptions_v2_CoreV2_FRESHBUILD_20260213.zip -d ./_patch53
cp -r ./_patch53/patch/. .

python core_v2/migrations/part53_billing_migrate.py
python core_v2/apply_part53_billing.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity checks
- /billing shows current plan (defaults to free)
- /billing/upgrade creates request
- /admin/billing shows requests + allows setting plan/status
- /admin/plans lets admin edit plan metadata

Notes
- Payments module (Part 27) can later mark subscriptions active automatically.
