# Part 29 — Auth v1: Signup/Login + Sessions + Roles (core_v2)

This part upgrades core_v2 from "email-in-URL" to real accounts:
- ✅ Signup (email + password)
- ✅ Login / Logout
- ✅ Session cookie (keeps you signed in)
- ✅ Roles: user / admin
- ✅ Admin Users page (promote/deactivate)
- ✅ Membership/credits are tied to email (Part 28)

Backwards compatibility:
- Admin token URLs still work (`?token=...`) but now you can also use **admin role** without tokens.

---

## Install (Termux)

```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part29_Auth_Login_Sessions_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch29
unzip -o ~/GrowBiz_v4_Part29_Auth_Login_Sessions_CoreV2.zip -d ./_patch29
cp -r ./_patch29/patch/. .

# apply db patch (safe)
cd core_v2
python apply_part29_db_patch.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
cd ..
python -m core_v2.app_v2
```

---

## Create your first admin (recommended)

If you don't already have an admin user, create one:

```sh
cd ~/growbiz_v3_stitched_demo/app
python core_v2/create_admin_user_v2.py admin@example.com 'StrongPassword123!'
```

Then login at:
- http://127.0.0.1:5800/login

---

## Quick sanity links
- http://127.0.0.1:5800/signup
- http://127.0.0.1:5800/login
- http://127.0.0.1:5800/account
- http://127.0.0.1:5800/admin/users   (admin role OR ?token=ADMIN12345)
- http://127.0.0.1:5800/admin/members (from Part 28)
- http://127.0.0.1:5800/admin/payments (from Part 27/28)

Route dump:
- http://127.0.0.1:5800/__routes

---

## Notes
- Passwords are hashed (werkzeug).
- This is still a "lite" auth layer suitable for early phase.
- Part 30 will add: password reset flow + email verification (optional) + rate limiting.
