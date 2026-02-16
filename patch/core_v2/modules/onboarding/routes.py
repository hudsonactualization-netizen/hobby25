# Part 51 onboarding routes: PART51-20260213-e302664f
from __future__ import annotations
from flask import Blueprint, request, session, redirect, render_template, jsonify
from ..services import business_profile

bp = Blueprint("onboarding", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

@bp.get("/onboarding")
def onboarding_get():
    if not _email():
        return redirect("/login?next=/onboarding")
    prof = business_profile.get_profile(_email()) or {}
    return render_template("onboarding.html", p=prof, error="")

@bp.post("/onboarding")
def onboarding_post():
    if not _email():
        return redirect("/login?next=/onboarding")
    try:
        p = business_profile.upsert_profile(
            email=_email(),
            business_name=request.form.get("business_name",""),
            whatsapp=request.form.get("whatsapp",""),
            category=request.form.get("category",""),
            primary_goal=request.form.get("primary_goal",""),
        )
        return redirect("/")
    except Exception as e:
        prof = {
            "business_name": request.form.get("business_name",""),
            "whatsapp": request.form.get("whatsapp",""),
            "category": request.form.get("category",""),
            "primary_goal": request.form.get("primary_goal",""),
        }
        return render_template("onboarding.html", p=prof, error=str(e))

@bp.get("/me/business")
def business_get():
    if not _email():
        return redirect("/login?next=/me/business")
    prof = business_profile.get_profile(_email()) or {}
    return render_template("business_profile.html", p=prof, saved=request.args.get("saved",""))

@bp.post("/me/business")
def business_post():
    if not _email():
        return redirect("/login?next=/me/business")
    business_profile.upsert_profile(
        email=_email(),
        business_name=request.form.get("business_name",""),
        whatsapp=request.form.get("whatsapp",""),
        category=request.form.get("category",""),
        primary_goal=request.form.get("primary_goal",""),
    )
    return redirect("/me/business?saved=1")

@bp.get("/api/me/business")
def api_business():
    if not _email():
        return jsonify({"ok": False, "error": "not_logged_in"}), 401
    prof = business_profile.get_profile(_email()) or {}
    return jsonify({"ok": True, "profile": prof})
