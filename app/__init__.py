"""
FLAKE Student Portal – Application Factory
============================================

``create_app`` is the single entry-point used by ``run.py``, test
fixtures, and any WSGI server.  It wires together configuration,
extensions, blueprints, and error handlers.
"""

from __future__ import annotations

import os
from flask import Flask

from app.extensions import db, migrate, login_manager, csrf, socketio
from app.config import config
from app.routes import register_blueprints
from app.middleware.error_handlers import register_error_handlers


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application.

    Parameters
    ----------
    config_name : str
        Key into the ``config`` dict defined in ``app.config``.
        Defaults to ``'development'``.

    Returns
    -------
    Flask
        The fully-configured Flask application instance.
    """

    app = Flask(
        __name__,
        template_folder="templates",
        static_folder=os.path.join(os.pardir, "static"),
    )

    # ---------- Configuration ----------
    app.config.from_object(config[config_name])

    # ---------- Extensions ----------
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    socketio.init_app(app)

    # ---------- Flask-Login settings ----------
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id: str):
        """Load a user by primary-key for Flask-Login session handling."""
        from app.models.user import User  # deferred to avoid circular imports

        return db.session.get(User, int(user_id))

    # ---------- Blueprints ----------
    register_blueprints(app)

    # ---------- Error handlers ----------
    register_error_handlers(app)

    return app
