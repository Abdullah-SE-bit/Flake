"""
Admin Blueprint — admin dashboard and management routes.
"""

from flask import Blueprint, render_template, request
from flask_login import current_user

from app.middleware.auth_guard import admin_required
from app.models import (
    Department, Batch, Student, Teacher, Course, TeacherCourse, Enrollment,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ── Dashboard ─────────────────────────────────────────────────
@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    stats = {
        "total_students": Student.query.count(),
        "total_teachers": Teacher.query.count(),
        "total_courses": Course.query.count(),
        "departments": Department.query.all(),
    }
    return render_template("admin/dashboard.html", stats=stats, user=current_user.username)


# ── Student Departments ──────────────────────────────────────
@admin_bp.route("/student-departments")
@admin_required
def student_departments():
    departments = Department.query.all()
    dept_data = {}
    for dept in departments:
        students = Student.query.filter_by(department_id=dept.id).all()
        dept_data[dept] = students
    return render_template(
        "admin/student_departments.html",
        dept_data=dept_data, user=current_user.username,
    )


# ── Student Courses ──────────────────────────────────────────
@admin_bp.route("/student-courses")
@admin_bp.route("/student-courses/<int:student_id>")
@admin_required
def student_courses(student_id=None):
    students = Student.query.all()
    selected = None
    enrollments = []
    if student_id:
        selected = Student.query.get(student_id)
        if selected:
            enrollments = Enrollment.query.filter_by(
                student_id=selected.id, status="active"
            ).all()
    return render_template(
        "admin/student_courses.html",
        students=students, selected=selected,
        enrollments=enrollments, user=current_user.username,
    )


# ── Teacher Courses ──────────────────────────────────────────
@admin_bp.route("/teacher-courses")
@admin_required
def teacher_courses():
    teachers = Teacher.query.all()
    teacher_data = {}
    for t in teachers:
        tcs = TeacherCourse.query.filter_by(teacher_id=t.id).all()
        teacher_data[t] = [tc.course for tc in tcs if tc.course]
    return render_template(
        "admin/teacher_courses.html",
        teacher_data=teacher_data, user=current_user.username,
    )
