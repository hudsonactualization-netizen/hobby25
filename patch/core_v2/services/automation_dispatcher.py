from __future__ import annotations
# Part 32 fresh build: PART32-20260213-b36098c1
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple
import json
import time

@dataclass
class DispatchResult:
    ok: bool
    mode: str                  # "immediate" | "queued"
    message: str
    output: Optional[Dict[str, Any]] = None
    job_id: Optional[int] = None

def _now() -> int:
    return int(time.time())

def dispatch(
    automation_type: str,
    payload: Dict[str, Any],
    actor_email: str,
    *,
    db=None,
    enqueue_job=None,
    check_credits=None
) -> DispatchResult:
    automation_type = (automation_type or "").strip().lower()
    if not automation_type:
        return DispatchResult(False, "immediate", "Missing automation_type")

    supported = {
        "invoice_pdf": {"mode":"light", "cost": 1},
        "lead_outreach_plan": {"mode":"light", "cost": 1},
        "starter_site_generate": {"mode":"heavy", "cost": 3},
        "data_to_doc": {"mode":"light", "cost": 1},
    }
    if automation_type not in supported:
        return DispatchResult(False, "immediate", f"Unsupported automation_type: {automation_type}")

    meta = supported[automation_type]
    cost = int(meta.get("cost", 0))
    mode = meta.get("mode", "light")

    if check_credits and cost > 0:
        ok, reason = check_credits(actor_email, cost)
        if not ok:
            return DispatchResult(False, "immediate", reason or "Insufficient credits")

    if mode == "light":
        out: Dict[str, Any] = {"automation_type": automation_type, "actor": actor_email, "ts": _now()}

        if automation_type == "invoice_pdf":
            try:
                if db and hasattr(db, "create_invoice_from_payload"):
                    inv = db.create_invoice_from_payload(actor_email, payload)
                    out["invoice"] = inv
                    return DispatchResult(True, "immediate", "Invoice created", out)
            except Exception as e:
                return DispatchResult(False, "immediate", f"Invoice handler error: {e}")
            out["note"] = "Invoices handler not present; stub output only"
            out["payload"] = payload
            return DispatchResult(True, "immediate", "OK (stub)", out)

        if automation_type == "lead_outreach_plan":
            try:
                if db and hasattr(db, "generate_outreach_plan"):
                    plan = db.generate_outreach_plan(actor_email, payload)
                    out["plan"] = plan
                    return DispatchResult(True, "immediate", "Outreach plan generated", out)
            except Exception as e:
                return DispatchResult(False, "immediate", f"Leads handler error: {e}")
            out["note"] = "Leads handler not present; stub output only"
            out["payload"] = payload
            return DispatchResult(True, "immediate", "OK (stub)", out)

        if automation_type == "data_to_doc":
            out["document"] = {
                "title": payload.get("title") or "Generated Document",
                "fields": payload.get("fields") or {},
                "generated": True
            }
            return DispatchResult(True, "immediate", "Document generated", out)

        return DispatchResult(True, "immediate", "OK", out)

    if not enqueue_job:
        return DispatchResult(False, "immediate", "Heavy task requested but jobs queue not available. Install Part 31.")

    try:
        job_id = enqueue_job(kind=automation_type, payload=payload, created_by=actor_email)
        return DispatchResult(True, "queued", "Queued", output={"queued": True}, job_id=job_id)
    except Exception as e:
        return DispatchResult(False, "immediate", f"Queue error: {e}")
