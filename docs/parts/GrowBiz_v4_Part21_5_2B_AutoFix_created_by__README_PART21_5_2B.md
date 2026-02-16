GrowBiz v4 — Part 21.5.2B AutoFix: publish_jobs.created_by NOT NULL (no manual edits)

What it does:
- Patches fulfillment_engine.py in-place to include created_by in queued publish jobs
- Adds verify script so you can confirm the loaded module is the patched one

Commands:
cd ~/growbiz_v3_stitched_demo/app
python fix_publish_jobs_created_by.py
python verify_fulfillment_engine.py
export SVDIR=$PREFIX/var/service
sv restart growbiz

Then submit a package request again.
