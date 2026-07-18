from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Task

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    total = Task.query.filter_by(user_id=current_user.id).count()
    completed = Task.query.filter_by(user_id=current_user.id, is_completed=True).count()
    pending = total - completed

    recent_tasks = (
        Task.query.filter_by(user_id=current_user.id)
        .order_by(Task.created_at.desc())
        .limit(5)
        .all()
    )

    completion_rate = round((completed / total) * 100) if total else 0

    return render_template(
        "dashboard/index.html",
        total=total,
        completed=completed,
        pending=pending,
        completion_rate=completion_rate,
        recent_tasks=recent_tasks,
    )
