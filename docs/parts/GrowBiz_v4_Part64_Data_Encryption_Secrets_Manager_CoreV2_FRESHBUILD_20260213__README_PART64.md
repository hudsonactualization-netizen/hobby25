# GrowBiz v4 — Part 64 (FRESH BUILD)
# Data Encryption + Secrets Manager — CoreV2
Build ID: PART64-20260213-ad42bbd0

Adds:
- Lightweight field-level encryption utility (Fernet-based if available, fallback base64 warning mode)
- Secrets manager for API keys (stored encrypted in DB)
- Admin UI for managing secrets: /admin/secrets
- Helper functions: get_secret(key), set_secret(key, value)
- Automatic encryption key bootstrap (stored in data/.master_key)

New routes:
- GET  /admin/secrets
- POST /admin/secrets

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part64_Data_Encryption_Secrets_Manager_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch64
unzip -o ~/GrowBiz_v4_Part64_Data_Encryption_Secrets_Manager_CoreV2_FRESHBUILD_20260213.zip -d ./_patch64
cp -r ./_patch64/patch/. .

python core_v2/migrations/part64_secrets_migrate.py
python core_v2/apply_part64_secrets.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -i http://127.0.0.1:5800/admin/secrets | head
