GrowBiz v4 — Part 21.5.2 Hotfix: publish_jobs.created_by NOT NULL

Fix:
- When your existing publish_jobs table has NOT NULL created_by, auto-fulfillment now sets created_by='system' (or actor)

Install:
1) Copy patch into app folder (overwrites fulfillment_engine.py)
2) Restart growbiz
3) Submit a package request again; you should see auto_slug + auto_job_id generated.
