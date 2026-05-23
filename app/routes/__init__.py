"""
Blueprint registration helper.

Import and register every blueprint here so the application factory
only needs a single ``register_blueprints(app)`` call.
"""

from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask


def register_blueprints(app: "Flask") -> None:
    """Register all application blueprints on *app*."""
    from app.routes.auth import auth_bp
    from app.routes.student import student_bp
    from app.routes.teacher import teacher_bp
    from app.routes.admin import admin_bp
    from app.routes.messaging import messaging_bp
    from app.routes.feedback import feedback_bp
    from app.routes.announcements import announcements_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(messaging_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(announcements_bp)

    # Root URL → landing page
    @app.route("/")
    def index():
        from flask import redirect, url_for
        return redirect(url_for("auth.landing"))

    # Legacy URLs for backward compatibility
    @app.route("/login_S.html", methods=["GET", "POST"])
    def legacy_login_s():
        from flask import redirect, url_for
        return redirect(url_for("auth.login", role="student"))

    @app.route("/login_T.html", methods=["GET", "POST"])
    def legacy_login_t():
        from flask import redirect, url_for
        return redirect(url_for("auth.login", role="teacher"))

    @app.route("/login_A.html", methods=["GET", "POST"])
    def legacy_login_a():
        from flask import redirect, url_for
        return redirect(url_for("auth.login", role="admin"))
