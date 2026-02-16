from flask import Blueprint, jsonify
import time, os
from ..services.db import connect

bp = Blueprint("status", __name__)
START = time.time()

@bp.get("/status")
def status():
    uptime = int(time.time() - START)
    # crude DB sanity + module counters
    counts = {}
    try:
        con = connect()
        cur = con.cursor()
        for tbl in ["settings","branding","audit_plus","policies"]:
            try:
                r = cur.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()
                counts[tbl] = int(r[0])
            except Exception:
                counts[tbl] = None
        con.close()
    except Exception:
        counts = {"db":"error"}
    return jsonify({
        "ok": True,
        "uptime_sec": uptime,
        "tables": counts
    })
