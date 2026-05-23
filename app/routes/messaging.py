"""
Messaging Blueprint — inbox and real-time chat via Socket.IO.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user
from flask_socketio import emit, join_room

from app.middleware.auth_guard import role_required
from app.extensions import socketio, db
from app.services.message_service import MessageService

messaging_bp = Blueprint("messaging", __name__, url_prefix="/messages")


# ── Student Inbox ─────────────────────────────────────────────
@messaging_bp.route("/student")
@role_required("student")
def student_inbox():
    profile = current_user.student
    if not profile:
        return redirect(url_for("auth.landing"))
    contacts = MessageService.get_student_contacts(profile.id)
    return render_template("messaging/inbox_student.html", contacts=contacts, student=profile)


# ── Teacher Inbox ─────────────────────────────────────────────
@messaging_bp.route("/teacher")
@role_required("teacher")
def teacher_inbox():
    profile = current_user.teacher
    if not profile:
        return redirect(url_for("auth.landing"))
    contacts = MessageService.get_teacher_contacts(profile.id)
    return render_template("messaging/inbox_teacher.html", contacts=contacts, teacher=profile)


# ── Admin Inbox ───────────────────────────────────────────────
@messaging_bp.route("/admin")
@role_required("admin")
def admin_inbox():
    contacts = MessageService.get_admin_contacts()
    return render_template("messaging/inbox_admin.html", contacts=contacts, user=current_user.username)


# ── Conversation API ──────────────────────────────────────────
@messaging_bp.route("/conversation/<int:other_user_id>")
@role_required("student", "teacher", "admin")
def conversation(other_user_id):
    messages = MessageService.get_conversation(current_user.id, other_user_id)
    MessageService.mark_as_read(other_user_id, current_user.id)
    from app.models import User
    other = User.query.get(other_user_id)
    if request.args.get("format") == "json":
        return jsonify(messages)
    return render_template(
        "messaging/conversation.html",
        messages=messages, other_user=other, current_user_id=current_user.id,
    )


# ── Socket.IO Events ─────────────────────────────────────────
@socketio.on("connect")
def handle_connect():
    if current_user.is_authenticated:
        join_room(str(current_user.id))


@socketio.on("send_message")
def handle_send_message(data):
    if not current_user.is_authenticated:
        return

    receiver_id = data.get("receiver_id")
    body = data.get("message", "").strip()

    if not receiver_id or not body:
        return

    msg = MessageService.send_message(current_user.id, int(receiver_id), body)

    payload = {
        "sender_id": current_user.id,
        "receiver_id": int(receiver_id),
        "message": body,
        "timestamp": msg.timestamp.isoformat() if msg.timestamp else "",
    }
    # Send to receiver's room
    emit("receive_message", payload, room=str(receiver_id))
    # Echo back to sender
    emit("receive_message", payload, room=str(current_user.id))
