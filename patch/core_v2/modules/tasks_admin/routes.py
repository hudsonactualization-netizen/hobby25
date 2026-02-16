from flask import Blueprint, render_template, redirect
from ..services.async_tasks import list_tasks, requeue, cancel
from ..services.audit_policies import log_event

bp = Blueprint("tasks_admin", __name__)

@bp.get("/admin/tasks")
def tasks_list():
    tasks = list_tasks(300)
    return render_template("admin_tasks.html", tasks=tasks)

@bp.post("/admin/tasks/<int:task_id>/requeue")
def tasks_requeue(task_id: int):
    requeue(task_id)
    log_event(actor="admin", action="task_requeue", target=str(task_id), meta={})
    return redirect("/admin/tasks")

@bp.post("/admin/tasks/<int:task_id>/cancel")
def tasks_cancel(task_id: int):
    cancel(task_id)
    log_event(actor="admin", action="task_cancel", target=str(task_id), meta={})
    return redirect("/admin/tasks")
