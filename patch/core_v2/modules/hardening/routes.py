# Part 59 Routes — PART59-20260213-c5b3ed79
from flask import Blueprint, request, jsonify
from ..services.hardening import rate_limit, security_headers, is_maintenance, toggle_maintenance

bp = Blueprint("hardening", __name__)

@bp.before_app_request
def guard():
    ip = request.remote_addr
    if not rate_limit(ip):
        return jsonify({"error":"rate_limited"}), 429
    if is_maintenance() and not request.path.startswith("/admin"):
        return jsonify({"error":"maintenance_mode"}), 503

@bp.after_app_request
def add_headers(response):
    return security_headers(response)

@bp.get("/__health_full")
def full_health():
    return jsonify({"status":"ok","mode":"production_ready"})

@bp.post("/admin/system/maintenance/on")
def maintenance_on():
    toggle_maintenance(True)
    return jsonify({"maintenance":"enabled"})

@bp.post("/admin/system/maintenance/off")
def maintenance_off():
    toggle_maintenance(False)
    return jsonify({"maintenance":"disabled"})
