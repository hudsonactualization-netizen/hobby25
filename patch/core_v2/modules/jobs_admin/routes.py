from flask import Blueprint, render_template, request, redirect
from ..services.jobs import list_jobs, retry, cancel, enqueue
from ..services.audit_policies import log_event

bp = Blueprint("jobs_admin", __name__)

@bp.get("/admin/jobs")
def jobs_list():
    status = request.args.get("status","").strip() or None
    jobs = list_jobs(status=status, limit=300)
    return render_template("admin_jobs.html", jobs=jobs, status=status)

@bp.post("/admin/jobs/<int:job_id>/retry")
def jobs_retry(job_id):
    retry(job_id, delay_sec=0)
    log_event(actor="admin", action="job_retry", target=f"job:{job_id}", meta={})
    return redirect("/admin/jobs")

@bp.post("/admin/jobs/<int:job_id>/cancel")
def jobs_cancel(job_id):
    cancel(job_id)
    log_event(actor="admin", action="job_cancel", target=f"job:{job_id}", meta={})
    return redirect("/admin/jobs")

@bp.post("/admin/jobs/run_once")
def jobs_run_once():
    from core_v2.worker import run_once
    ok = run_once()
    log_event(actor="admin", action="job_run_once", target="worker", meta={"ran": ok})
    return redirect("/admin/jobs")

@bp.post("/admin/jobs/enqueue_demo")
def enqueue_demo():
    kind = request.form.get("kind","export_pack")
    enqueue(kind=kind, payload={"demo": True}, created_by="admin", max_attempts=5, delay_sec=0)
    log_event(actor="admin", action="job_enqueue", target=kind, meta={"demo": True})
    return redirect("/admin/jobs")
