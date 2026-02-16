GrowBiz v4 — Part 20.1: Publish Registry (Jobs + Status UI)

This part adds:
- SQLite publish_jobs table + helper functions
- Admin pages to view and manually update publish status
- Client page to view publish status from the portal

What it does NOT do yet:
- It does NOT publish to the internet. That is Part 20.2+.

Install:
1) Copy patch into your app folder
2) Run: python apply_part20_1_publish_registry.py
3) Restart GrowBiz

Sanity links:
- Admin jobs list:    http://127.0.0.1:5700/admin/publish/jobs
- Client publish page: http://127.0.0.1:5700/c/<TOKEN>/publish

Queue a job (admin):
POST to /admin/publish/queue with fields:
- site_slug (required)
- source_path (required)  e.g. data/generated_sites/<slug>/index.html OR data/generated_sites/<slug>.zip
- business_name (optional)
- client_token (optional)
- target: subdomain|github_pages|cloudflare_pages
- custom_domain (optional)

Quick queue using curl (example):
curl -X POST http://127.0.0.1:5700/admin/publish/queue \
  -d "site_slug=amigos-xxxxxx" \
  -d "source_path=data/generated_sites/amigos-xxxxxx/index.html" \
  -d "business_name=Amigos" \
  -d "client_token=<TOKEN>" \
  -d "target=subdomain"
