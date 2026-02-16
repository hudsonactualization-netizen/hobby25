# Part 59 Hardening Layer — PART59-20260213-c5b3ed79

from flask import request, jsonify
import time

REQUEST_LOG = {}
MAINTENANCE_MODE = False

def rate_limit(ip, limit=120, window=60):
    now = time.time()
    key = ip or "unknown"
    data = REQUEST_LOG.get(key, [])
    data = [t for t in data if now - t < window]
    if len(data) >= limit:
        return False
    data.append(now)
    REQUEST_LOG[key] = data
    return True

def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response

def is_maintenance():
    return MAINTENANCE_MODE

def toggle_maintenance(state: bool):
    global MAINTENANCE_MODE
    MAINTENANCE_MODE = state
