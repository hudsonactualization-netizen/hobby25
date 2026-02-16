GrowBiz v4 — Part 21.5: Package-to-Delivery Automation (Self-Serve → Auto Generate → Auto Queue Publish)

What happens automatically when a client submits a package request:
1) Generate a modern starter site (single-file) into:
   data/generated_sites/<slug>/index.html
2) Queue a publish job (target=subdomain) into data/control_panel.db publish_jobs
3) Best-effort audit log entry if audit_log table exists
4) Shows the auto slug/job on the request confirmation page
5) Admin view: /admin/fulfillment

Install:
1) Copy patch into app folder
2) Run: python apply_part21_5_package_to_delivery.py
3) Restart growbiz
4) Test: submit a request at /pricing → Request Standard → Submit
5) Run publisher: /admin/publish/run
6) Open public: https://<trycloudflare>/pub/<slug>/

Notes:
- This is designed to be robust even if your existing publish_jobs schema differs.
- If publish_jobs table doesn't exist, it creates a minimal one.
