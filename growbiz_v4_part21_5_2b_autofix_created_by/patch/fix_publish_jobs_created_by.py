import pathlib, re, sys

FE = pathlib.Path.cwd() / "fulfillment_engine.py"
if not FE.exists():
    print("ERROR: fulfillment_engine.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = FE.read_text(encoding="utf-8")

# Ensure created_by is present in queue_publish_job signature and row dict
changed = False

# 1) Signature: add created_by param if missing
sig_pat = r"def\s+queue_publish_job\(([^)]*)\)\s*:"
m = re.search(sig_pat, s)
if not m:
    print("ERROR: queue_publish_job not found")
    sys.exit(1)

params = m.group(1)
if "created_by" not in params:
    # insert before closing with default
    new_params = params.rstrip() + ', created_by: str="system"'
    s = s[:m.start(1)] + new_params + s[m.end(1):]
    changed = True

# 2) Row dict: ensure created_by included
if '"created_by"' not in s and "'created_by'" not in s:
    # If row dict exists, add created_by line after error_detail if found, else before created_at_utc
    s2 = re.sub(
        r'("error_detail"\s*:\s*[^,\n]+,\s*)',
        r'\1            "created_by": created_by or "system",\n',
        s,
        count=1
    )
    if s2 != s:
        s = s2
        changed = True
    else:
        s2 = re.sub(
            r'("created_at_utc"\s*:\s*[^,\n]+,\s*)',
            r'            "created_by": created_by or "system",\n\1',
            s,
            count=1
        )
        if s2 != s:
            s = s2
            changed = True

# 3) Make fulfill_package_request pass actor into created_by if signature supports it
if "created_by=" not in s:
    s2 = re.sub(
        r'job_id\s*=\s*queue_publish_job\(\s*',
        r'job_id = queue_publish_job(\n        created_by=actor or "system",\n        ',
        s,
        count=1
    )
    # The above is risky if formatting differs. Instead, only add created_by kwarg in the call if a call exists.
    # We'll do a safer targeted insertion if we see "target=\"subdomain\"" within the call.
    s = s  # no-op if not matched

# Safer insertion: in fulfill_package_request call, inject created_by kwarg before closing )
call_pat = r"(queue_publish_job\([\s\S]*?target\s*=\s*\"subdomain\"[\s\S]*?\))"
m2 = re.search(call_pat, s)
if m2 and "created_by" not in m2.group(1):
    call = m2.group(1)
    call2 = call[:-1] + ',\n        created_by=actor or "system"\n    )'
    s = s[:m2.start(1)] + call2 + s[m2.end(1):]
    changed = True

# 4) Ensure _ensure_publish_jobs_table includes created_by column in case table creation is used
if re.search(r"CREATE TABLE publish_jobs", s) and "created_by" not in s.split("CREATE TABLE publish_jobs",1)[1].split(")")[0]:
    # Insert created_by column before created_at_utc if present
    s2 = re.sub(r"(error_detail\s+TEXT,\s*)\n(\s*created_at_utc\s+TEXT)", r"\1\n        created_by TEXT,\n\2", s, count=1)
    if s2 != s:
        s = s2
        changed = True

FE.write_text(s, encoding="utf-8")

print("OK: patched fulfillment_engine.py for publish_jobs.created_by")
print("File:", FE)
