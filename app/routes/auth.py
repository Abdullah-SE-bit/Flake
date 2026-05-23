"""
Auth Blueprint — login, logout, password management.
Replaces the login/logout routes from the old monolithic app.py.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# ── Landing page ──────────────────────────────────────────────
@auth_bp.route("/")
def landing():
    """Main landing page with role selector."""
    return render_template("main.html")


# ── Unified login ─────────────────────────────────────────────
@auth_bp.route("/login", methods=["GET", "POST"])
@auth_bp.route("/login/<role>", methods=["GET", "POST"])
def login(role="student"):
    if role not in ("student", "teacher", "admin"):
        flash("Invalid login type.", "danger")
        return redirect(url_for("auth.landing"))

    template_map = {
        "student": "auth/login_s.html",
        "teacher": "auth/login_t.html",
        "admin": "auth/login_a.html",
    }

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        user = AuthService.authenticate(username, password)
        if user and user.role == role:
            AuthService.login(user)
            home_map = {
                "student": "student.home",
                "teacher": "teacher.home",
                "admin": "admin.dashboard",
            }
            return redirect(url_for(home_map[role]))
        flash("Invalid ID or Password.", "danger")

    return render_template(template_map[role])


# ── Legacy login URLs (backward compatibility) ────────────────
@auth_bp.route("/login_S.html", methods=["GET", "POST"])
def login_student_legacy():
    return login("student")


@auth_bp.route("/login_T.html", methods=["GET", "POST"])
def login_teacher_legacy():
    return login("teacher")


@auth_bp.route("/login_A.html", methods=["GET", "POST"])
def login_admin_legacy():
    return login("admin")


# ── Logout ────────────────────────────────────────────────────
@auth_bp.route("/logout")
@login_required
def logout():
    AuthService.logout()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.landing"))


# ── Change password ───────────────────────────────────────────
@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        old_pw = request.form.get("old_password", "")
        new_pw = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")

        if new_pw != confirm:
            flash("New passwords do not match.", "danger")
        elif len(new_pw) < 4:
            flash("Password must be at least 4 characters.", "danger")
        elif AuthService.change_password(current_user, old_pw, new_pw):
            flash("Password changed successfully!", "success")
            return redirect(url_for("auth.change_password"))
        else:
            flash("Current password is incorrect.", "danger")

    return render_template("auth/change_password.html")
