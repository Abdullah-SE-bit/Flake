"""
FLAKE Student Portal - Centralised Error Handlers
==================================================

Call :func:`register_error_handlers` once during application factory
setup to install consistent 403 / 404 / 500 handlers.

Behaviour:
* **JSON clients** (``Accept: application/json`` or XHR) receive a
  JSON body with ``{"error": ..., "status": ...}``.
* **Browser clients** are flashed a human-readable message and
  redirected to the home page.  This avoids the need for dedicated
  error templates during early development — swap in ``render_template``
  calls later when error pages are ready.
"""

from __future__ import annotations

from flask import Flask, flash, jsonify, redirect, request, url_for


def _wants_json() -> bool:
    """Return ``True`` when the client prefers a JSON response."""
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    return (
        best == "application/json"
        or request.is_json
        or request.headers.get("X-Requested-With", "").lower() == "xmlhttprequest"
    )


def register_error_handlers(app: Flask) -> None:
    """Attach HTTP error handlers to *app*.

    Parameters
    ----------
    app:
        The Flask application (or application factory output) to
        register handlers on.

    Registered codes
    ----------------
    * **403** – Forbidden / Access Denied
    * **404** – Not Found
    * **500** – Internal Server Error
    """

    @app.errorhandler(403)
    def forbidden(error):  # noqa: ARG001
        if _wants_json():
            return jsonify({"error": "Access denied", "status": 403}), 403
        flash("Access denied. You do not have permission to perform this action.", "danger")
        return redirect(url_for("auth.login"))

    @app.errorhandler(404)
    def page_not_found(error):  # noqa: ARG001
        if _wants_json():
            return jsonify({"error": "Page not found", "status": 404}), 404
        flash("The page you are looking for does not exist.", "warning")
        return redirect(url_for("auth.login"))

    @app.errorhandler(500)
    def internal_server_error(error):  # noqa: ARG001
        if _wants_json():
            return jsonify({"error": "Internal server error", "status": 500}), 500
        flash(
            "An unexpected error occurred. Please try again later or contact support.",
            "danger",
        )
        return redirect(url_for("auth.login"))
