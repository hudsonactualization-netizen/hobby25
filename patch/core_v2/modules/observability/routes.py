# Part 46: PART46-20260213-185b099e
from __future__ import annotations
import os, platform, sqlite3
from datetime import datetime, timezone
from flask import Blueprint, request, session, render_template, jsonify, redirect
from ..services import db as dbs

bp = Blueprint("observability", __name__, url_prefix="")

LOG_PATH = os.path.join(os.path.expanduser("~"), "growbiz_corev2.log")

def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _email():
    return (session.get("email") or "").strip().lower()

def _role():
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_login(next_path="/admin/logs"):
    if not _email():
        return redirect("/login?next=" + next_path)
    return None

def _tail_lines(path: str, n: int=200):
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            block = 4096
            data = b""
            while size > 0 and data.count(b"\n") <= n:
                step = min(block, size)
                size -= step
                f.seek(size)
                data = f.read(step) + data
            lines = data.splitlines()[-n:]
            return [l.decode("utf-8", "replace") for l in lines]
    except FileNotFoundError:
        return [f"(log not found at {path})"]
    except Exception as e:
        return [f"(log tail error: {e})"]

@bp.get("/healthz")
def healthz():
    ok = True
    detail = {"time_utc": _utc_now()}
    try:
        con = sqlite3.connect(dbs.DB_PATH)
        con.execute("SELECT 1").fetchone()
        con.close()
        detail["db"] = "ok"
        detail["db_path"] = dbs.DB_PATH
    except Exception as e:
        ok = False
        detail["db"] = "fail"
        detail["db_error"] = str(e)
        detail["db_path"] = getattr(dbs, "DB_PATH", None)
    return (jsonify({"ok": ok, **detail}), 200 if ok else 500)

@bp.get("/status")
def status():
    return jsonify({
        "ok": True,
        "build_id": "PART46-20260213-185b099e",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "pid": os.getpid(),
        "time_utc": _utc_now(),
        "workspace_id": session.get("workspace_id"),
        "email": _email() or None,
    })

@bp.get("/admin/logs")
def admin_logs():
    r = _require_login("/admin/logs")
    if r: return r
    if _role() != "admin":
        return redirect("/")
    n = int(request.args.get("n","200") or 200)
    lines = _tail_lines(LOG_PATH, n=n)
    return render_template("admin_logs.html", lines=lines, log_path=LOG_PATH, n=n, build_id="PART46-20260213-185b099e")

@bp.get("/admin/logs/raw")
def admin_logs_raw():
    r = _require_login("/admin/logs/raw")
    if r: return r
    if _role() != "admin":
        return jsonify({"error":"forbidden"}), 403
    n = int(request.args.get("n","200") or 200)
    return jsonify({"log_path": LOG_PATH, "n": n, "lines": _tail_lines(LOG_PATH, n=n)})
