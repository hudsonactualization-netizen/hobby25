# Part 38: PART38-20260213-76b71515
from __future__ import annotations
import os, shutil, sqlite3, time, zipfile
from flask import Blueprint, send_file, request, redirect, session, jsonify, render_template_string

bp = Blueprint("system_admin", __name__, url_prefix="/admin/system")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _is_admin() -> bool:
    try:
        from ..services import db as dbs
        u = dbs.get_user(_email())
        return bool(u) and (u.get("role") == "admin")
    except Exception:
        return bool(_email())

def _db_path() -> str:
    from ..services import db as dbs
    return dbs.DB_PATH

def _settings_path() -> str:
    dbp = _db_path()
    return os.path.join(os.path.dirname(dbp), "settings.json")

@bp.get("/backup")
def system_backup():
    if not _is_admin():
        return redirect("/login?next=/admin/system/backup")
    dbp = _db_path()
    ts = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
    tmpdir = os.path.join(os.environ.get("TMPDIR", "/tmp"), "growbiz_backup")
    os.makedirs(tmpdir, exist_ok=True)

    db_copy = os.path.join(tmpdir, "core_v2.db")
    shutil.copy2(dbp, db_copy)

    settings_copy = None
    sp = _settings_path()
    if os.path.exists(sp):
        settings_copy = os.path.join(tmpdir, "settings.json")
        shutil.copy2(sp, settings_copy)

    out_zip = os.path.join(tmpdir, f"growbiz_backup_{ts}.zip")
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(db_copy, arcname="core_v2.db")
        if settings_copy:
            z.write(settings_copy, arcname="settings.json")

    return send_file(out_zip, as_attachment=True, download_name=os.path.basename(out_zip))

@bp.get("/export")
def system_export():
    if not _is_admin():
        return redirect("/login?next=/admin/system/export")
    con = sqlite3.connect(_db_path())
    con.row_factory = sqlite3.Row
    data = {}
    for table in ["users","payments","invoices","leads","referrals","notification_outbox"]:
        try:
            rows = con.execute(f"SELECT * FROM {table}").fetchall()
            data[table] = [dict(r) for r in rows]
        except Exception:
            data[table] = []
    con.close()
    return jsonify({"ok": True, "exported_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "data": data})

@bp.get("/restore")
def system_restore_form():
    if not _is_admin():
        return redirect("/login?next=/admin/system/restore")
    html = """<!doctype html>
<html><head><meta charset='utf-8'><title>Restore</title></head>
<body style='font-family:system-ui;max-width:720px;margin:24px auto;'>
  <h2>Restore from backup</h2>
  <p>Upload a backup zip created by <code>/admin/system/backup</code> (contains core_v2.db and optional settings.json).</p>
  <form method='post' enctype='multipart/form-data'>
    <input type='file' name='file' accept='.zip' required />
    <button type='submit'>Restore</button>
  </form>
  <p><a href='/admin/system/backup'>Back</a></p>
</body></html>"""
    return render_template_string(html)

@bp.post("/restore")
def system_restore_post():
    if not _is_admin():
        return redirect("/login?next=/admin/system/restore")
    f = request.files.get("file")
    if not f:
        return "No file uploaded", 400

    tmpdir = os.path.join(os.environ.get("TMPDIR", "/tmp"), "growbiz_restore")
    os.makedirs(tmpdir, exist_ok=True)
    zpath = os.path.join(tmpdir, "restore.zip")
    f.save(zpath)

    with zipfile.ZipFile(zpath, "r") as z:
        z.extractall(tmpdir)

    db_file = os.path.join(tmpdir, "core_v2.db")
    if not os.path.exists(db_file):
        return "Invalid backup: core_v2.db missing", 400

    shutil.copy2(db_file, _db_path())

    settings_file = os.path.join(tmpdir, "settings.json")
    if os.path.exists(settings_file):
        shutil.copy2(settings_file, _settings_path())

    return redirect("/admin/system/backup")
