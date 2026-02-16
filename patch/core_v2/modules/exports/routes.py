# Part 49: PART49-20260213-cbaf3f62
from __future__ import annotations
import os
from flask import Blueprint, request, session, redirect, render_template, send_file, abort
from ..services import db as dbs
from ..services import site_export

bp = Blueprint("exports", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

def _role():
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

@bp.get("/admin/exports")
def admin_exports():
    if not _email():
        return redirect("/login?next=/admin/exports")
    if _role() != "admin":
        return redirect("/")
    sites = site_export.list_generated_sites()
    jobs = site_export.list_jobs(limit=50)
    return render_template("admin_exports.html", sites=sites, jobs=jobs)

@bp.post("/admin/exports/new")
def admin_exports_new():
    if not _email():
        return redirect("/login?next=/admin/exports")
    if _role() != "admin":
        return redirect("/")
    slug = (request.form.get("site_slug") or "").strip()
    target = (request.form.get("target") or "generic").strip()
    label = (request.form.get("label") or "").strip()
    if not slug:
        return redirect("/admin/exports")
    job_id = site_export.create_export(created_by=_email() or "admin", site_slug=slug, target=target, label=label)
    return redirect(f"/admin/exports/{job_id}")

@bp.get("/admin/exports/<int:job_id>")
def admin_exports_view(job_id: int):
    if not _email():
        return redirect(f"/login?next=/admin/exports/{job_id}")
    if _role() != "admin":
        return redirect("/")
    job = site_export.get_job(job_id)
    if not job:
        abort(404)
    return render_template("admin_export_view.html", job=job)

@bp.get("/admin/exports/<int:job_id>/download")
def admin_exports_download(job_id: int):
    if not _email():
        return redirect(f"/login?next=/admin/exports/{job_id}")
    if _role() != "admin":
        return redirect("/")
    job = site_export.get_job(job_id)
    if not job:
        abort(404)
    fp = job.get("file_path") or ""
    if not fp or not os.path.isfile(fp):
        abort(404)
    return send_file(fp, as_attachment=True, download_name=os.path.basename(fp))
