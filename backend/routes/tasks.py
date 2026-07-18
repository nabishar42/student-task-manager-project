from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_
from extensions import db
from models import Task, Category
from forms import TaskForm, CategoryForm

tasks_bp = Blueprint("tasks", __name__)


def _category_choices():
    cats = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    return [(0, "-- No Category --")] + [(c.id, c.name) for c in cats]


def _filtered_tasks(search, category_id, status):
    """Shared filter/sort logic used by both the normal page load and the
    AJAX partial below, so the two can never drift out of sync (previously
    the AJAX route had its own separate, incomplete copy of this logic and
    wasn't even wired up to the frontend)."""
    query = Task.query.filter_by(user_id=current_user.id)

    if search:
        query = query.filter(
            or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%"))
        )
    if category_id:
        query = query.filter_by(category_id=category_id)
    if status == "completed":
        query = query.filter_by(is_completed=True)
    elif status == "pending":
        query = query.filter_by(is_completed=False)

    return query.order_by(Task.due_date.is_(None), Task.due_date.asc(), Task.created_at.desc()).all()


@tasks_bp.route("/tasks")
@login_required
def list_tasks():
    search = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    status = request.args.get("status", "")

    task_list = _filtered_tasks(search, category_id, status)
    categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()

    return render_template(
        "tasks/list.html",
        tasks=task_list,
        categories=categories,
        search=search,
        selected_category=category_id,
        status=status,
    )


@tasks_bp.route("/tasks/search")
@login_required
def search_tasks_ajax():
    """Real AJAX endpoint used by main.js to filter the task list without a
    full page reload. Returns a rendered HTML fragment (not JSON) so the
    card markup has exactly one source of truth -- the Jinja partial --
    instead of duplicating it as a hand-built JS template, which would be
    an easy way to reintroduce an XSS bug by forgetting to escape a title
    or description on the client side."""
    search = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    status = request.args.get("status", "")

    task_list = _filtered_tasks(search, category_id, status)
    return render_template("tasks/_task_grid.html", tasks=task_list)


@tasks_bp.route("/tasks/new", methods=["GET", "POST"])
@login_required
def create_task():
    form = TaskForm()
    form.category.choices = _category_choices()

    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            due_date=form.due_date.data,
            priority=form.priority.data,
            category_id=form.category.data if form.category.data != 0 else None,
            user_id=current_user.id,
        )
        db.session.add(task)
        db.session.commit()
        flash("Task created successfully!", "success")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/form.html", form=form, mode="create")


@tasks_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    form = TaskForm(obj=task)
    form.category.choices = _category_choices()

    if request.method == "GET":
        form.category.data = task.category_id or 0

    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        task.due_date = form.due_date.data
        task.priority = form.priority.data
        task.category_id = form.category.data if form.category.data != 0 else None
        db.session.commit()
        flash("Task updated successfully!", "success")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/form.html", form=form, mode="edit", task=task)


@tasks_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": True})
    flash("Task deleted.", "info")
    return redirect(url_for("tasks.list_tasks"))


@tasks_bp.route("/tasks/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    task.is_completed = not task.is_completed
    db.session.commit()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": True, "is_completed": task.is_completed})
    return redirect(url_for("tasks.list_tasks"))


@tasks_bp.route("/categories", methods=["GET", "POST"])
@login_required
def categories():
    form = CategoryForm()
    if form.validate_on_submit():
        exists = Category.query.filter_by(name=form.name.data, user_id=current_user.id).first()
        if exists:
            flash("Category already exists.", "warning")
        else:
            cat = Category(
                name=form.name.data,
                color=form.color.data or "#6366f1",
                user_id=current_user.id,
            )
            db.session.add(cat)
            db.session.commit()
            flash("Category added.", "success")
        return redirect(url_for("tasks.categories"))

    cats = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    return render_template("tasks/categories.html", form=form, categories=cats)


@tasks_bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
@login_required
def delete_category(cat_id):
    cat = Category.query.filter_by(id=cat_id, user_id=current_user.id).first_or_404()
    db.session.delete(cat)
    db.session.commit()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": True})
    flash("Category deleted.", "info")
    return redirect(url_for("tasks.categories"))
