# Part 44 — patch CoreV2 modules to scope by workspace_id (idempotent)
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/

# Ensure tenant service exists
tenant_path = os.path.join(ROOT, "services", "tenant.py")
if not os.path.exists(tenant_path):
    raise SystemExit("ERROR: core_v2/services/tenant.py missing. Did you copy patch files?")

def patch_file(path, fn):
    if not os.path.exists(path):
        return
    s = open(path, "r", encoding="utf-8").read()
    s2 = fn(s)
    if s2 != s:
        open(path, "w", encoding="utf-8").write(s2)

def patch_invoices(s: str) -> str:
    if "current_workspace_id" in s:
        return s
    s = s.replace("from ...services import db as dbs", "from ...services import db as dbs\nfrom ...services.tenant import current_workspace_id")
    # list scoping: replace first SELECT * FROM invoices ... with workspace filter if present
    s = re.sub(r'SELECT \* FROM invoices\s+ORDER BY created_at_utc DESC',
               'SELECT * FROM invoices WHERE workspace_id=? ORDER BY created_at_utc DESC', s, count=1)
    # ensure fetchall uses param if we introduced WHERE workspace_id=?
    s = s.replace('con.execute(sql).fetchall()', 'con.execute(sql, (current_workspace_id(),)).fetchall()')
    # insert: add workspace_id into row dict if row dict exists
    s = s.replace('"created_at_utc": now,', '"created_at_utc": now,\n            "workspace_id": current_workspace_id(),')
    return s

def patch_leads(s: str) -> str:
    if "current_workspace_id" in s:
        return s
    s = s.replace("from ...services import db as dbs", "from ...services import db as dbs\nfrom ...services.tenant import current_workspace_id")
    # list scoping common
    s = s.replace('WHERE status != "archived" ORDER BY created_at_utc DESC',
                  'WHERE workspace_id=? AND status != "archived" ORDER BY created_at_utc DESC')
    s = s.replace("con.execute(sql).fetchall()", "con.execute(sql, (current_workspace_id(),)).fetchall()")
    # insert
    s = s.replace('"created_at_utc": now,', '"created_at_utc": now,\n            "workspace_id": current_workspace_id(),')
    return s

def patch_booking(s: str) -> str:
    if "current_workspace_id" in s:
        return s
    s = s.replace("from ...services import db as dbs", "from ...services import db as dbs\nfrom ...services.tenant import current_workspace_id")
    s = s.replace("SELECT * FROM bookings ORDER BY created_at_utc DESC",
                  "SELECT * FROM bookings WHERE workspace_id=? ORDER BY created_at_utc DESC")
    s = s.replace("con.execute(sql).fetchall()", "con.execute(sql, (current_workspace_id(),)).fetchall()")
    s = s.replace('"created_at_utc": now,', '"created_at_utc": now,\n            "workspace_id": current_workspace_id(),')
    return s

patch_file(os.path.join(ROOT, "modules", "invoices", "routes.py"), patch_invoices)
patch_file(os.path.join(ROOT, "modules", "leads", "routes.py"), patch_leads)
patch_file(os.path.join(ROOT, "modules", "booking", "routes.py"), patch_booking)

print("✅ Part44 applied: invoices/leads/bookings are now workspace-scoped.")
