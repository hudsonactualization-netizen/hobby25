import os, json
from typing import Dict, Any
from .audit_policies import get_policies

def in_maintenance_window() -> bool:
    p = get_policies() if callable(get_policies) else {}
    try:
        start = p.get("maintenance_window_start","02:00")
        end = p.get("maintenance_window_end","04:00")
        import datetime as _dt
        now = _dt.datetime.utcnow().strftime("%H:%M")
        return start <= now <= end
    except Exception:
        return False

def handle(job_id:int, kind:str, payload:Dict[str,Any]):
    if in_maintenance_window():
        raise RuntimeError("Maintenance window active (policy).")

    if kind == "export_pack":
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        exp_dir = os.path.join(root, "data", "exports")
        os.makedirs(exp_dir, exist_ok=True)
        path = os.path.join(exp_dir, f"export_pack_job_{job_id}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"job_id":job_id,"payload":payload}, f, indent=2)
        return {"export_path": path}

    if kind == "publish_site":
        try:
            import importlib
            pub = importlib.import_module("publisher")
            pub.publish_site(
                site_slug=payload.get("site_slug",""),
                source_path=payload.get("source_path",""),
                target=payload.get("target","subdomain"),
                custom_domain=payload.get("custom_domain") or None
            )
            return {"ok": True}
        except Exception as e:
            raise RuntimeError(f"publish_site failed: {e}")

    if kind == "generate_invoice_pdf":
        invoice_id = payload.get("invoice_id","")
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        exp_dir = os.path.join(root, "data", "exports")
        os.makedirs(exp_dir, exist_ok=True)
        path = os.path.join(exp_dir, f"invoice_{invoice_id}_job_{job_id}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("PDF generation placeholder. Integrate invoices PDF renderer if available.\n")
            f.write(f"invoice_id={invoice_id}\n")
        return {"path": path}

    raise RuntimeError(f"Unknown job kind: {kind}")
