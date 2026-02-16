# Part 58 Routes — PART58-20260213-c5ec2bdb
from flask import Blueprint, jsonify, session, render_template
from ..services.insights_engine import generate_insights

bp = Blueprint("insights", __name__)

def fake_metrics():
    return {
        "leads": 3,
        "invoices": 0,
        "bookings": 12,
        "trial_status": "active"
    }

@bp.get("/insights")
def user_insights():
    data = generate_insights(fake_metrics())
    return render_template("insights.html", insights=data)

@bp.get("/admin/insights")
def admin_insights():
    data = generate_insights(fake_metrics())
    return jsonify({"admin_insights": data})

@bp.get("/__insights_debug")
def debug():
    return jsonify({"insights": generate_insights(fake_metrics())})
