# GrowBiz v4 — Part 47 (FRESH BUILD) — Security Hardening + Rate Limiting + Abuse Protection (CoreV2)

Build ID: PART47-20260213-c894c805

Goal:
Add a lightweight but effective abuse protection layer for CoreV2:
- Global rate limiting (per IP + path bucket)
- Login brute-force throttling (per IP + email hash)
- Auto temporary IP blocks
- Security events log
- Admin security dashboard

New routes:
- GET  /admin/security
- POST /admin/security/unblock

Install (Termux):
cd ~
termux-storage-get ~/GrowBiz_v4_Part47_Security_RateLimit_Abuse_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch47
unzip -o ~/GrowBiz_v4_Part47_Security_RateLimit_Abuse_CoreV2_FRESHBUILD_20260213.zip -d ./_patch47
cp -r ./_patch47/patch/. .

python core_v2/migrations/part47_security_migrate.py
python core_v2/apply_part47_security.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
- http://127.0.0.1:5800/admin/security (admin)
- http://127.0.0.1:5800/status
