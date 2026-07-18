from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy.exc import IntegrityError
from extensions import db, limiter
from models import User
from forms import RegisterForm, LoginForm

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("10 per hour")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower()
        username = form.username.data

        # Pre-check for a friendly, field-specific error message in the
        # common case. This alone still has a race condition -- two
        # concurrent requests can both pass the check before either commits
        # -- so it is backed by a try/except around the actual insert below,
        # which is the part that's actually safe against races.
        if User.query.filter_by(email=email).first() or User.query.filter_by(username=username).first():
            # Deliberately generic: telling an attacker exactly whether the
            # email or the username was the conflict makes it trivial to
            # enumerate which emails/usernames already have accounts.
            flash("That email or username is already registered. Try logging in instead.", "danger")
            return redirect(url_for("auth.register"))

        user = User(username=username, email=email)
        user.set_password(form.password.data)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("That email or username is already registered. Try logging in instead.", "danger")
            return redirect(url_for("auth.register"))

        flash("Account created successfully! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get("next")
            # Never redirect to an external site via the `next` param -- an
            # attacker could craft a login link like
            # /login?next=https://evil.example.com and use it for phishing
            # after a legitimate-looking login. Only allow relative paths.
            if next_page and not next_page.startswith("/"):
                next_page = None
            flash(f"Welcome back, {user.username}!", "success")
            return redirect(next_page or url_for("dashboard.index"))
        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
