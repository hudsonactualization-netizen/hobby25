from flask import Blueprint, render_template, request, send_file
import io, os
from ..services.sync_export import list_items, build_export_zip
from ..services.audit_policies import log_event

bp = Blueprint("sync_export", __name__)

@bp.get("/admin/sync_queue")
def sync_queue():
    items = list_items(200)
    return render_template("admin_sync_queue.html", items=items)

@bp.get("/admin/export_pack")
def export_pack_page():
    return render_template("admin_export_pack.html")

@bp.post("/admin/export_pack")
def export_pack_build():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    data = build_export_zip(root)
    log_event(actor="admin", action="export_pack", target="core_v2", meta={"bytes": len(data)})
    return send_file(io.BytesIO(data), mimetype="application/zip", as_attachment=True, download_name="growbiz_export_pack.zip")
