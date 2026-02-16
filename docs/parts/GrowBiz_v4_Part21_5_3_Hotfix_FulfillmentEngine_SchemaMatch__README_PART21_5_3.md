GrowBiz v4 — Part 21.5.3 Hotfix: publish_jobs schema match (created_by + last_error)

Your publish_jobs schema (confirmed):
- created_at_utc NOT NULL
- updated_at_utc NOT NULL
- created_by NOT NULL
- site_slug NOT NULL
- source_path NOT NULL
- target NOT NULL
- status NOT NULL
- last_error (optional)

This patch overwrites fulfillment_engine.py to:
- include created_by in inserts
- use last_error instead of error_detail
- include created_at_utc / updated_at_utc

Install:
1) Copy patch into app folder
2) Restart growbiz
3) Verify:
   python verify_created_by.py
4) Submit package request again; should show auto_slug + auto_job_id (no NOT NULL error).
