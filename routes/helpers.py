from datetime import datetime, date
from functools import wraps
from flask import session, redirect, url_for, flash
from models import User


def get_current_user():
    """Return the currently signed-in User object, or None."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


def login_required(view):
    """Require an authenticated session."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        user = get_current_user()
        if user is None:
            session.clear()
            flash("Please sign in using a demo account to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def role_required(role: str):
    """Require an authenticated user with a specific role ('admin' or 'resident')."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = get_current_user()
            if user is None:
                session.clear()
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("auth.login"))
            if user.role != role:
                flash("You do not have permission to access that section.", "danger")
                target = "admin.dashboard" if user.is_admin else "resident.dashboard"
                return redirect(url_for(target))
            return view(*args, **kwargs)

        return wrapped

    return decorator


def parse_date_safe(value: str, fallback: date | None = None) -> date | None:
    """Parse an ISO YYYY-MM-DD date string safely."""
    if not value:
        return fallback
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError:
        return fallback
