from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import User
from routes.helpers import get_current_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    user = get_current_user()
    if user:
        return redirect(url_for("admin.dashboard" if user.is_admin else "resident.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    user = get_current_user()
    if user:
        return redirect(url_for("admin.dashboard" if user.is_admin else "resident.dashboard"))

    sample_residents = (
        User.query.filter_by(role="resident").order_by(User.full_name.asc()).all()
    )

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return render_template("login.html", sample_residents=sample_residents)

        found = User.query.filter_by(username=username).first()
        if found and found.check_password(password):
            session["user_id"] = found.id
            session["user_role"] = found.role
            flash(f"Signed in as {found.full_name}.", "success")
            return redirect(url_for("admin.dashboard" if found.is_admin else "resident.dashboard"))

        flash("Invalid demo credentials. Use the quick role buttons or sample credentials below.", "danger")

    return render_template("login.html", sample_residents=sample_residents)


@auth_bp.route("/demo-login", methods=["POST"])
def demo_login():
    """One-click role selector for reviewers."""
    username = request.form.get("username", "").strip()
    role = request.form.get("role", "").strip()

    user = None
    if username:
        user = User.query.filter_by(username=username).first()
    elif role in ("admin", "resident"):
        user = User.query.filter_by(role=role).order_by(User.id.asc()).first()

    if not user:
        flash("Selected demo account was not found.", "danger")
        return redirect(url_for("auth.login"))

    session["user_id"] = user.id
    session["user_role"] = user.role
    flash(f"Entered demo as {user.full_name} ({user.role.title()}).", "success")
    return redirect(url_for("admin.dashboard" if user.is_admin else "resident.dashboard"))


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out of the demo session.", "info")
    return redirect(url_for("auth.login"))
