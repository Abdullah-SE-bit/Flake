"""
Feedback Blueprint — submit and view course/teacher evaluations.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user

from app.middleware.auth_guard import student_required, teacher_required, admin_required
from app.services.feedback_service import FeedbackService

feedback_bp = Blueprint("feedback", __name__, url_prefix="/feedback")


# ── Student: list courses for feedback ────────────────────────
@feedback_bp.route("/student")
@student_required
def student_list():
    profile = current_user.student
    courses = FeedbackService.get_courses_for_feedback(profile.id) if profile else []
    return render_template("student/feedback_list.html", courses=courses, student=profile)


# ── Student: submit feedback form ─────────────────────────────
@feedback_bp.route("/student/submit/<int:course_id>/<int:teacher_id>", methods=["GET", "POST"])
@student_required
def student_submit(course_id, teacher_id):
    profile = current_user.student
    if not profile:
        return redirect(url_for("auth.landing"))

    if request.method == "POST":
        data = {
            "teaching_quality": int(request.form.get("teaching_quality", 0)),
            "course_content": int(request.form.get("course_content", 0)),
            "difficulty_level": int(request.form.get("difficulty_level", 0)),
            "teacher_rating": int(request.form.get("teacher_rating", 0)),
            "classroom_environment": request.form.get("classroom_environment", ""),
            "assessment_fairness": request.form.get("assessment_fairness", ""),
            "learning_resources": request.form.get("learning_resources", ""),
            "course_organization": request.form.get("course_organization", ""),
            "suggestions": request.form.get("suggestions", ""),
        }
        try:
            FeedbackService.submit_feedback(profile.id, course_id, teacher_id, data)
            flash("Feedback submitted successfully!", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("feedback.student_list"))

    from app.models import Course, Teacher
    course = Course.query.get(course_id)
    teacher = Teacher.query.get(teacher_id)
    return render_template(
        "student/feedback_form.html",
        course=course, teacher=teacher, student=profile,
    )


# ── Teacher: view feedback ────────────────────────────────────
@feedback_bp.route("/teacher")
@teacher_required
def teacher_view():
    profile = current_user.teacher
    summary = FeedbackService.get_teacher_feedback(profile.id) if profile else []
    return render_template("teacher/feedback_view.html", feedback=summary, teacher=profile)


# ── Admin: view all feedback ─────────────────────────────────
@feedback_bp.route("/admin")
@admin_required
def admin_view():
    course_id = request.args.get("course_id", type=int)
    teacher_id = request.args.get("teacher_id", type=int)
    feedback_list = FeedbackService.get_all_feedback(course_id, teacher_id)
    from app.models import Course, Teacher
    courses = Course.query.all()
    teachers = Teacher.query.all()
    return render_template(
        "admin/feedback_view.html",
        feedback=feedback_list, courses=courses, teachers=teachers,
        user=current_user.username,
    )
