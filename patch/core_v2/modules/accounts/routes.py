# Part 50 accounts: PART50-20260213-7f17bf8d
from __future__ import annotations
from flask import Blueprint, request, session, redirect, render_template
from ..services import db as dbs

bp = Blueprint("accounts", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

@bp.get("/signup")
def signup_get():
    if _email():
        return redirect("/me")
    return render_template("signup.html", error="")

@bp.post("/signup")
def signup_post():
    if _email():
        return redirect("/me")
    email = (request.form.get("email") or "").strip().lower()
    pw = (request.form.get("password") or "")
    try:
        dbs.create_user(email, pw, role="user")
        session["email"] = email
        return redirect("/me")
    except Exception as e:
        return render_template("signup.html", error=str(e))

@bp.get("/me")
def me():
    if not _email():
        return redirect("/login?next=/me")
    u = dbs.get_user(_email()) or {"email": _email(), "role":"user"}
    return render_template("profile.html", user=u)

@bp.get("/logout")
def logout():
    session.clear()
    return redirect("/")
