"""
FLAKE Student Portal - Auth Guard Middleware
============================================

Role-based access-control decorators built on top of Flask-Login.

Usage::

    from app.middleware.auth_guard import student_required, role_required

    @app.route("/dashboard")
    @student_required
    def student_dashboard():
        ...

    @app.route("/admin/panel")
    @role_required("teacher", "admin")
    def shared_panel():
        ...

Each decorator first ensures the user is authenticated (via
``login_required``), then verifies that ``current_user.role`` matches
one of the allowed roles.  On failure the user is redirected to the
login page with a flash message.
"""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required


def role_required(*roles: str) -> Callable:
    """Decorator factory that restricts a view to specific user roles.

    Parameters
    ----------
    *roles:
        One or more role strings (e.g. ``"student"``, ``"teacher"``,
        ``"admin"``).  The check is **case-insensitive**.

    Returns
    -------
    Callable
        A decorator that wraps the target view function.

    Examples
    --------
    >>> @role_required("teacher", "admin")
    ... def manage_grades():
    ...     ...
    """
    allowed: set[str] = {r.lower() for r in roles}

    def decorator(view_func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view_func)
        @login_required
        def wrapped_view(*args: Any, **kwargs: Any) -> Any:
            user_role: str = getattr(current_user, "role", "") or ""
            if user_role.lower() not in allowed:
                flash("Access denied. You do not have permission to view this page.", "danger")
                return redirect(url_for("auth.login"))
            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator


# ── convenience shortcuts ────────────────────────────────────────

def student_required(view_func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator that restricts a view to authenticated **students**.

    Equivalent to ``@role_required("student")``.
    """
    return role_required("student")(view_func)


def teacher_required(view_func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator that restricts a view to authenticated **teachers**.

    Equivalent to ``@role_required("teacher")``.
    """
    return role_required("teacher")(view_func)


def admin_required(view_func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator that restricts a view to authenticated **admins**.

    Equivalent to ``@role_required("admin")``.
    """
    return role_required("admin")(view_func)
