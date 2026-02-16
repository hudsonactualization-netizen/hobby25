# Part 39: PART39-20260213-00fd3f62
import time
from functools import wraps
from flask import request, jsonify

# Simple in-memory trackers (early phase)
_ip_hits = {}
_user_usage = {}  # user_email -> {feature: count}

DAILY_LIMITS = {
    "invoice_generate": 20,
    "lead_import": 5,
    "document_generate": 30,
}

RATE_LIMIT_PER_MINUTE = 120

def _minute_bucket():
    return int(time.time() // 60)

def rate_limit_check():
    ip = request.remote_addr or "unknown"
    bucket = _minute_bucket()
    key = (ip, bucket)
    _ip_hits[key] = _ip_hits.get(key, 0) + 1
    return _ip_hits[key] <= RATE_LIMIT_PER_MINUTE

def enforce_limits(feature_key):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            from flask import session
            user = session.get("email") or "guest"
            if not rate_limit_check():
                return jsonify({"error": "Rate limit exceeded"}), 429

            if feature_key in DAILY_LIMITS:
                usage = _user_usage.setdefault(user, {})
                usage[feature_key] = usage.get(feature_key, 0) + 1
                if usage[feature_key] > DAILY_LIMITS[feature_key]:
                    return jsonify({"error": "Daily limit reached"}), 403

            return f(*args, **kwargs)
        return wrapper
    return decorator
