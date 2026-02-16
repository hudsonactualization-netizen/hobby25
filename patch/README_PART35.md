# GrowBiz v4 — Part 35 (FRESH BUILD) — CoreV2 API + Webhooks

Build ID: PART35-20260213-767cb476

Adds:
- API keys (hashed) stored in SQLite
- REST-ish JSON API endpoints under /api/v1
- Webhook inbox endpoint /webhooks/inbound (stores payloads + logs analytics event if available)

## New Routes
Admin UI:
- GET/POST /admin/api-keys (create/revoke API keys)  [admin only]

API (JSON):
- GET /api/v1/health
- GET /api/v1/me
- POST /api/v1/docs (creates a document; requires Part 33 docs tables or ships its own docs_db helper)
- POST /api/v1/events (logs a system event; analytics optional)

Webhooks:
- POST /webhooks/inbound (stores inbound payload; can be used by forms, Zapier-like tools later)

## Auth
Send API key in header:
- X-API-Key: <key>

## Install
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part35_API_Webhooks_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch35
unzip -o ~/GrowBiz_v4_Part35_API_Webhooks_CoreV2_FRESHBUILD_20260213.zip -d ./_patch35
cp -r ./_patch35/patch/. .

python core_v2/apply_part35_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity checks
- Open admin (login first): http://127.0.0.1:5800/admin/api-keys
- API health (with key): curl -H "X-API-Key: <KEY>" http://127.0.0.1:5800/api/v1/health

## Notes
- API keys are shown ONLY once on creation. Copy immediately.
- Revoked keys stop working immediately.