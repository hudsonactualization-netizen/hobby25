# Part 37: PART37-20260213-ca8d99e1
from __future__ import annotations
import smtplib
from email.mime.text import MIMEText
from typing import Dict, Any
from .settings_io import merge_defaults, read_settings
from .notifications_db import mark_status, get_notification

def _smtp_cfg() -> Dict[str, Any]:
    s = merge_defaults(read_settings())
    return (s.get("smtp") or {}) if isinstance(s, dict) else {}

def send_notification(db_path: str, notif_id: str) -> Dict[str, Any]:
    n = get_notification(db_path, notif_id)
    if not n:
        return {"ok": False, "error": "not found"}
    ch = (n.get("channel") or "").strip().lower()

    if ch == "whatsapp":
        phone = (n.get("audience") or "").replace("+","").replace(" ","")
        link = "https://wa.me/" + phone + "?text=" + (n.get("body") or "")
        mark_status(db_path, notif_id, "sent", "")
        return {"ok": True, "channel": "whatsapp", "link": link}

    if ch == "internal":
        mark_status(db_path, notif_id, "sent", "")
        return {"ok": True, "channel": "internal"}

    if ch == "email":
        cfg = _smtp_cfg()
        host = cfg.get("host")
        port = int(cfg.get("port") or 0) or 587
        username = cfg.get("username")
        password = cfg.get("password")
        use_tls = bool(cfg.get("use_tls", True))
        from_email = cfg.get("from_email") or (username or "no-reply@example.com")
        to_email = n.get("audience") or ""
        subj = n.get("title") or "GrowBiz"
        body = n.get("body") or ""

        if not host or not username or not password:
            print("[GrowBiz] EMAIL NOT SENT (SMTP not configured) ->", to_email, subj)
            mark_status(db_path, notif_id, "sent", "smtp not configured (logged only)")
            return {"ok": True, "channel": "email", "note": "smtp not configured; logged only"}

        try:
            msg = MIMEText(body, "plain", "utf-8")
            msg["Subject"] = subj
            msg["From"] = from_email
            msg["To"] = to_email
            with smtplib.SMTP(host, port, timeout=20) as s:
                if use_tls:
                    s.starttls()
                s.login(username, password)
                s.sendmail(from_email, [to_email], msg.as_string())
            mark_status(db_path, notif_id, "sent", "")
            return {"ok": True, "channel": "email"}
        except Exception as e:
            mark_status(db_path, notif_id, "failed", str(e))
            return {"ok": False, "error": str(e)}

    mark_status(db_path, notif_id, "failed", "unknown channel")
    return {"ok": False, "error": "unknown channel"}
