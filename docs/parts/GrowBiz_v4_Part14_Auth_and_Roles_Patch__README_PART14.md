# GrowBiz v4 — Part 14: Auth + Roles Upgrade (Admin / Staff)

This is an **upgrade patch** you apply on top of your running GrowBiz stitched demo:
`~/growbiz_v3_stitched_demo/app`

## What Part 14 adds
- Login page: `/login`
- Session auth for all `/admin*` routes
- Users table (SQLite) with roles:
  - `admin` (full access + manage users)
  - `staff` (operational access; cannot manage users)
- First-admin bootstrap script

Client token links (`/c/<token>`, `/p/<token>`) still work as before.

---

## Apply (Termux)

### 0) Backup (recommended)
```bash
cd ~
cp -r growbiz_v3_stitched_demo/app growbiz_v3_stitched_demo/app_backup_before_part14
```

### 1) Unzip
```bash
cd ~
unzip GrowBiz_v4_Part14_Auth_and_Roles_Patch.zip
```

### 2) Copy patch files into your app
```bash
cp -r growbiz_v4_part14_auth_roles_patch/patch/* ~/growbiz_v3_stitched_demo/app/
```

### 3) Create your first admin
```bash
cd ~/growbiz_v3_stitched_demo/app
python create_admin_user.py admin@example.com "StrongPassword123!"
```

### 4) Restart
If you use Termux services:
```bash
export SVDIR=$PREFIX/var/service
sv restart growbiz
```

---

## Use
- Login: `http://127.0.0.1:5700/login`
- Admin: `http://127.0.0.1:5700/admin`
- Users (admin only): `http://127.0.0.1:5700/admin/users`

---

## Production note
Set `FLASK_SECRET_KEY` in cloud (Render/Koyeb) for secure sessions.
