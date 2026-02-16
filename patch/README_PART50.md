# GrowBiz v4 — Part 50 (FRESH BUILD) — Signup + User Profile (CoreV2)
Build ID: PART50-20260213-7f17bf8d

Goal
Enable **public user signup** (email + password) and a **basic profile page** in CoreV2.
This is the foundation for true self-serve onboarding.

What this adds
- /signup (public)
- /me (profile)
- /logout (session clear)
- Uses CoreV2 users table (creates it if missing)
- Password hashing with PBKDF2 (stdlib)

New routes (CoreV2 :5800)
- GET/POST /signup
- GET      /me
- GET      /logout

Install
cd ~
termux-storage-get ~/GrowBiz_v4_Part50_Signup_Profile_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch50
unzip -o ~/GrowBiz_v4_Part50_Signup_Profile_CoreV2_FRESHBUILD_20260213.zip -d ./_patch50
cp -r ./_patch50/patch/. .

python core_v2/migrations/part50_users_migrate.py
python core_v2/apply_part50_accounts.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity checks
- http://127.0.0.1:5800/signup
- create an account -> redirected to /me
