# Part 43: PART43-20260213-54647b29
from __future__ import annotations
from typing import Optional, Tuple
from flask import session, request
from .config_dynamic import get_config
from . import db as dbs
from .usage_meter import increment_usage, get_usage_today

FEATURE_PREFIXES = [
    ("/leads", ("features","leadgen")),
    ("/book", ("features","booking")),
    ("/docs", ("features","documents")),
    ("/documents", ("features","documents")),
    ("/ref", ("features","referrals")),
    ("/referrals", ("features","referrals")),
]

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _workspace_id() -> str:
    return (session.get("workspace_id") or "").strip()

def _user_plan() -> str:
    try:
        u = dbs.get_user(_email())
        p = (u.get("plan") if u else None) or "free"
        return str(p).lower()
    except Exception:
        return "free"

def feature_enabled_for_request(path: str) -> bool:
    cfg = get_config()
    for prefix, keypath in FEATURE_PREFIXES:
        if path.startswith(prefix):
            cur = cfg
            for k in keypath:
                cur = cur.get(k, {}) if isinstance(cur, dict) else {}
            return bool(cur) if isinstance(cur, (bool,int,str)) else False
    return True

def _plan_limit(feature_key: str) -> Optional[int]:
    cfg = get_config()
    plan = _user_plan()
    plans = (cfg.get("plans") or {})
    p = plans.get(plan) or plans.get("free") or {}
    if feature_key == "invoice_generate":
        return int(p.get("invoice_limit", 10))
    if feature_key == "lead_import":
        return 5 if plan == "free" else 50 if plan == "pro" else 500
    if feature_key == "document_generate":
        return 30 if plan == "free" else 300 if plan == "pro" else 3000
    return None

def enforce_quota(feature_key: str) -> Tuple[bool, str]:
    wid = _workspace_id()
    if not wid:
        return True, "no-workspace"
    limit = _plan_limit(feature_key)
    if limit is None:
        return True, "no-limit"
    used = get_usage_today(dbs.DB_PATH, wid, feature_key)
    if used >= limit:
        return False, f"Daily limit reached for {feature_key} ({used}/{limit}). Upgrade to increase limits."
    increment_usage(dbs.DB_PATH, wid, feature_key, by=1)
    return True, "ok"
