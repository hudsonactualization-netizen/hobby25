# Part 28 — Membership + Entitlements + Credits Engine (core_v2)

This part introduces a simple **entitlements layer** so the system can decide:
- Who is **Free / Starter / Pro**
- What each plan can access
- How many **credits** a user has (renewable)
- Upgrade prompts (pricing can stay hidden until value)

It connects to Part 27 Payments:
- When admin marks a payment proof as **approved**, the system can **grant a plan** for that email.

---

## Install (Termux)

```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part28_Entitlements_Credits_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch28
unzip -o ~/GrowBiz_v4_Part28_Entitlements_Credits_CoreV2.zip -d ./_patch28
cp -r ./_patch28/patch/. .

# apply db patch (safe)
cd core_v2
python apply_part28_db_patch.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
cd ..
python -m core_v2.app_v2
```

---

## Admin token
Admin URLs require `?token=YOURTOKEN`
Default: `ADMIN12345` (from settings.json)

---

## Quick sanity links (5800)

Admin:
- /admin/members?token=ADMIN12345
- /admin/members/grant?token=ADMIN12345

Payments (from Part 27):
- /admin/payments?token=ADMIN12345

Public helper:
- /whoami?email=you@email.com   (shows plan + credits)

Route dump:
- /__routes

---

## How it works
- Memberships are stored in sqlite: `core_v2/services/db.py` table `memberships`
- Credits are stored per email and can be renewed
- Plan mapping is stored in `settings.json` under `entitlements`

Part 29 will add real login + per-user sessions so email is not passed via query string.
