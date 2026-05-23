"""
Announcements Blueprint — create, view, comment, submit assignments.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user

from app.middleware.auth_guard import role_required, teacher_required, admin_required, student_required
from app.services.announcement_service import AnnouncementService
from app.models import Announcement, Department, Batch, Section, Course

announcements_bp = Blueprint("announcements", __name__, url_prefix="/announcements")


# ── Student view ──────────────────────────────────────────────
@announcements_bp.route("/student")
@student_required
def student_view():
    profile = current_user.student
    announcements = AnnouncementService.get_for_student(
        batch_id=profile.batch_id if profile else None,
        department_id=profile.department_id if profile else None,
        section_id=profile.section_id if profile else None,
    )
    return render_template(
        "announcements/student.html",
        announcements=announcements, student=profile,
    )


# ── Student: submit assignment ────────────────────────────────
@announcements_bp.route("/student/submit/<int:ann_id>", methods=["POST"])
@student_required
def student_submit(ann_id):
    profile = current_user.student
    file = request.files.get("file")
    if file and profile:
        result = AnnouncementService.submit_assignment(ann_id, profile.id, file)
        if result:
            flash("Assignment submitted!", "success")
        else:
            flash("Failed to upload file.", "danger")
    return redirect(url_for("announcements.student_view"))


# ── Teacher view ──────────────────────────────────────────────
@announcements_bp.route("/teacher")
@teacher_required
def teacher_view():
    profile = current_user.teacher
    my_announcements = AnnouncementService.get_for_teacher()
    created = Announcement.query.filter_by(created_by_id=current_user.id)\
        .order_by(Announcement.created_at.desc()).all()
    return render_template(
        "announcements/teacher.html",
        announcements=my_announcements, created=created, teacher=profile,
    )


# ── Teacher: create announcement ──────────────────────────────
@announcements_bp.route("/teacher/create", methods=["GET", "POST"])
@teacher_required
def teacher_create():
    profile = current_user.teacher
    if request.method == "POST":
        files = request.files.getlist("files")
        AnnouncementService.create_announcement(
            title=request.form.get("title", ""),
            body=request.form.get("body", ""),
            created_by_id=current_user.id,
            audience_role=request.form.get("audience_role", "student"),
            ann_type=request.form.get("type", "text"),
            course_id=request.form.get("course_id", type=int),
            batch_id=request.form.get("batch_id", type=int),
            department_id=request.form.get("department_id", type=int),
            section_id=request.form.get("section_id", type=int),
            due_at=request.form.get("due_at") or None,
            files=files if files else None,
        )
        flash("Announcement created!", "success")
        return redirect(url_for("announcements.teacher_view"))

    departments = Department.query.all()
    batches = Batch.query.all()
    sections = Section.query.all()
    from app.models import TeacherCourse
    tcs = TeacherCourse.query.filter_by(teacher_id=profile.id).all() if profile else []
    courses = [tc.course for tc in tcs if tc.course]

    return render_template(
        "announcements/create.html",
        departments=departments, batches=batches, sections=sections,
        courses=courses, teacher=profile,
    )


# ── Add comment (any logged-in user) ─────────────────────────
@announcements_bp.route("/comment/<int:ann_id>", methods=["POST"])
@role_required("student", "teacher", "admin")
def add_comment(ann_id):
    body = request.form.get("comment", "").strip()
    if body:
        AnnouncementService.add_comment(ann_id, current_user.id, body)
    return redirect(request.referrer or url_for("auth.landing"))


# ── Admin view ────────────────────────────────────────────────
@announcements_bp.route("/admin")
@admin_required
def admin_view():
    announcements = AnnouncementService.get_all()
    return render_template(
        "announcements/admin.html",
        announcements=announcements, user=current_user.username,
    )


# ── Admin: create announcement ────────────────────────────────
@announcements_bp.route("/admin/create", methods=["GET", "POST"])
@admin_required
def admin_create():
    if request.method == "POST":
        files = request.files.getlist("files")
        AnnouncementService.create_announcement(
            title=request.form.get("title", ""),
            body=request.form.get("body", ""),
            created_by_id=current_user.id,
            audience_role=request.form.get("audience_role", "all"),
            ann_type=request.form.get("type", "text"),
            batch_id=request.form.get("batch_id", type=int),
            department_id=request.form.get("department_id", type=int),
            section_id=request.form.get("section_id", type=int),
            due_at=request.form.get("due_at") or None,
            files=files if files else None,
        )
        flash("Announcement created!", "success")
        return redirect(url_for("announcements.admin_view"))

    departments = Department.query.all()
    batches = Batch.query.all()
    sections = Section.query.all()
    return render_template(
        "announcements/create.html",
        departments=departments, batches=batches, sections=sections,
        courses=[], teacher=None, user=current_user.username,
    )


# ── View submissions (teacher/admin) ─────────────────────────
@announcements_bp.route("/submissions/<int:ann_id>")
@role_required("teacher", "admin")
def view_submissions(ann_id):
    submissions = AnnouncementService.get_submissions(ann_id)
    ann = Announcement.query.get(ann_id)
    return render_template(
        "announcements/submissions.html",
        submissions=submissions, announcement=ann,
    )
