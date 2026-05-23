"""
FLAKE Student Portal - File Upload Helper
==========================================

Provides safe file-saving logic with:

* Extension allow-listing via :data:`ALLOWED_EXTENSIONS`
* Filename sanitisation (``werkzeug.utils.secure_filename``)
* UUID-based unique naming to prevent overwrites / path traversal
* Automatic subfolder creation under the configured ``UPLOAD_FOLDER``

Typical usage inside a Flask view::

    from app.utils.file_upload import save_uploaded_file

    result = save_uploaded_file(request.files.get("attachment"), subfolder="assignments")
    if result:
        url  = result["url"]
        mime = result["mime_type"]
"""

from __future__ import annotations

import os
import uuid
from typing import Optional

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

# ── configuration ────────────────────────────────────────────────
ALLOWED_EXTENSIONS: set[str] = {
    "pdf", "doc", "docx", "txt",
    "png", "jpg", "jpeg", "gif",
    "zip", "rar",
    "pptx", "xlsx",
}


def allowed_file(filename: str) -> bool:
    """Check whether *filename* has an extension in :data:`ALLOWED_EXTENSIONS`.

    Parameters
    ----------
    filename:
        The original (or secured) filename to validate.

    Returns
    -------
    bool
        ``True`` if the extension (case-insensitive) is permitted,
        ``False`` otherwise or if the filename is empty / has no
        extension.

    Examples
    --------
    >>> allowed_file("report.pdf")
    True
    >>> allowed_file("script.exe")
    False
    >>> allowed_file("")
    False
    """
    if not filename:
        return False
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(
    file_storage: Optional[FileStorage],
    subfolder: str = "announcements",
) -> Optional[dict[str, str]]:
    """Persist an uploaded file to disk and return its metadata.

    Parameters
    ----------
    file_storage:
        A Werkzeug ``FileStorage`` instance (typically from
        ``request.files``).  If ``None`` or the filename is empty the
        function returns ``None`` immediately.
    subfolder:
        Subdirectory under the application's configured
        ``UPLOAD_FOLDER`` (e.g. ``"announcements"``,
        ``"assignments"``).

    Returns
    -------
    dict | None
        On success a dictionary with:

        - ``filename`` – the *original* (secured) filename.
        - ``url`` – a URL-safe relative path suitable for serving via
          ``/static/uploads/<subfolder>/<unique>.<ext>``.
        - ``mime_type`` – the MIME type reported by the client (may be
          ``None`` if the browser did not send one).

        Returns ``None`` if the file is missing, has no filename, or
        its extension is not in :data:`ALLOWED_EXTENSIONS`.

    Raises
    ------
    OSError
        If the target directory cannot be created or the file cannot
        be written (e.g. permission error).  Callers should handle
        this at the view level.
    """
    if file_storage is None:
        return None

    original_filename: str = file_storage.filename or ""
    if not original_filename.strip():
        return None

    secured_name: str = secure_filename(original_filename)
    if not secured_name or not allowed_file(secured_name):
        return None

    # Build a collision-proof filename: <uuid>.<ext>
    extension: str = secured_name.rsplit(".", 1)[1].lower()
    unique_name: str = f"{uuid.uuid4().hex}.{extension}"

    # Resolve the upload directory and ensure it exists.
    upload_root: str = current_app.config.get(
        "UPLOAD_FOLDER",
        os.path.join(current_app.static_folder or "static", "uploads"),
    )
    target_dir: str = os.path.join(upload_root, subfolder)
    os.makedirs(target_dir, exist_ok=True)

    # Write to disk.
    dest_path: str = os.path.join(target_dir, unique_name)
    file_storage.save(dest_path)

    return {
        "filename": secured_name,
        "url": f"/static/uploads/{subfolder}/{unique_name}",
        "mime_type": file_storage.content_type,
    }
