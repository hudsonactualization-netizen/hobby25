# Part 57 Trial Routes — PART57-20260213-61fc2b4b
from flask import Blueprint, session, jsonify, redirect
from ..services import trial_engine

bp = Blueprint("trial", __name__)

@bp.get("/__trial_check")
def trial_check():
    email = (session.get("email") or "").lower()
    if not email:
        return jsonify({"trial":"none"})
    status = trial_engine.check_trial(email)
    return jsonify({"trial":status})

@bp.get("/admin/trials")
def list_trials():
    return "Trial dashboard active (basic view)."

@bp.post("/admin/trials/<email>/reset")
def reset(email):
    trial_engine.reset_trial(email)
    return redirect("/admin/trials")
