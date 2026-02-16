# GrowBiz v4 — Part 68 (FRESH BUILD)
# Public Marketing Site + Conversion Funnel (CoreV2)
Build ID: PART68-20260213-28fd5356

Goal:
Add a public-facing landing site that:
- Explains GrowBiz clearly ("operate smarter and grow digitally without technical headaches")
- Captures signups (email) and routes users into onboarding
- Soft-reveals pricing (your preference: hide pricing until value is experienced)
- Promotes referral credits + upgrade CTA

Adds Routes (CoreV2 :5800):
- /home          (public landing)
- /features
- /pricing       (soft reveal: shows plans only after login; otherwise shows value-first message)
- /signup        (lightweight lead capture + redirects to /onboarding if available)
- /status        (shows uptime windows + current maintenance state)
- /ref/<code>    (referral landing page points to /signup with ref code)
- /admin/leads   (simple captured leads list for you)

Notes:
- This does NOT replace your app dashboard (/). It's a marketing layer.
- Stores leads in settings.db (table: marketing_leads).
- Integrates with existing referral module if installed; otherwise uses a lightweight fallback.

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part68_Marketing_Landing_Funnel_Referral_Upgrade_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch68
unzip -o ~/GrowBiz_v4_Part68_Marketing_Landing_Funnel_Referral_Upgrade_CoreV2_FRESHBUILD_20260213.zip -d ./_patch68
cp -r ./_patch68/patch/. .

python core_v2/migrations/part68_marketing_migrate.py
python core_v2/apply_part68_marketing.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -i http://127.0.0.1:5800/home | head
curl -i http://127.0.0.1:5800/status | head
