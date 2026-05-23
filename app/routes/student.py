"""
Student Blueprint — all student-facing routes.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user

from app.middleware.auth_guard import student_required
from app.services.student_service import StudentService
from app.services.course_service import CourseService
from app.services.attendance_service import AttendanceService
from app.services.marks_service import MarksService
from app.services.timetable_service import TimetableService
from app.models import Course, PassedCourse

student_bp = Blueprint("student", __name__, url_prefix="/student")


# ── Home / Profile ────────────────────────────────────────────
@student_bp.route("/home")
@student_required
def home():
    profile = StudentService.get_profile(current_user.id)
    if not profile:
        flash("Student profile not found.", "danger")
        return redirect(url_for("auth.landing"))
    return render_template("student/home.html", student=profile)


# ── Attendance ────────────────────────────────────────────────
@student_bp.route("/attendance")
@student_required
def attendance():
    profile = StudentService.get_profile(current_user.id)
    summary = AttendanceService.get_student_summary(profile.id) if profile else []
    return render_template("student/attendance.html", attendance=summary, student=profile)


# ── Marks ─────────────────────────────────────────────────────
@student_bp.route("/marks")
@student_required
def marks():
    profile = StudentService.get_profile(current_user.id)
    marks_data = MarksService.get_student_marks(profile.id) if profile else []
    return render_template("student/marks.html", marks=marks_data, student=profile)


# ── Transcript ────────────────────────────────────────────────
@student_bp.route("/transcript")
@student_required
def transcript():
    profile = StudentService.get_profile(current_user.id)
    data = StudentService.get_transcript(profile.id) if profile else {}
    return render_template("student/transcript.html", transcript=data, student=profile)


# ── Course Registration ──────────────────────────────────────
@student_bp.route("/course-registration", methods=["GET", "POST"])
@student_required
def course_registration():
    profile = StudentService.get_profile(current_user.id)
    if not profile:
        flash("Student profile not found.", "danger")
        return redirect(url_for("student.home"))

    if request.method == "POST":
        payload = request.get_json(silent=True) if request.is_json else None
        selected = payload.get("courses", []) if payload else request.form.getlist("courses")

        if not selected:
            if request.is_json:
                return jsonify({"success": False, "error": "No courses selected"}), 400
            flash("Please select at least one course.", "warning")
            return redirect(url_for("student.course_registration"))

        course_ids: list[int] = []
        for value in selected:
            val_str = str(value).strip()
            if val_str.isdigit():
                course_ids.append(int(val_str))
                continue
            course = Course.query.filter_by(course_code=val_str).first()
            if course:
                course_ids.append(course.id)

        try:
            CourseService.register_courses(profile.id, course_ids)
        except Exception as e:
            if request.is_json:
                return jsonify({"success": False, "error": str(e)}), 400
            flash(f"Registration failed: {e}", "danger")
            return redirect(url_for("student.course_registration"))

        if request.is_json:
            return jsonify({"success": True})
        flash("Courses registered successfully!", "success")
        return redirect(url_for("student.course_registration"))

    sem = profile.current_semester
    sem_no = sem.number if sem else None
    available = CourseService.get_available_courses(profile.id, sem_no)
    retakes = CourseService.get_retake_courses(profile.id)
    enrolled = StudentService.get_enrolled_courses(profile.id)
    passed_codes = [
        pc.course.course_code
        for pc in PassedCourse.query.filter_by(student_id=profile.id).all()
        if pc.course
    ]

    courses = []
    for c in available:
        courses.append({
            "code": c["course_code"],
            "name": c["course_name"],
            "credits": c["credit_hours"],
            "semester": c["semester"],
            "prerequisite": c["prerequisite_code"],
            "type": "current",
        })
    for c in retakes:
        courses.append({
            "code": c["course_code"],
            "name": c["course_name"],
            "credits": c["credit_hours"],
            "semester": c.get("semester"),
            "prerequisite": None,
            "type": "retake",
        })

    enrolled_codes = [c["course_code"] for c in enrolled]
    student_info = {
        "batch": profile.batch.code if profile.batch else "",
        "degree_name": profile.department.name if profile.department else "",
    }

    return render_template(
        "student/course_registration.html",
        courses=courses,
        enrolled_courses=enrolled_codes,
        passed_courses=passed_codes,
        current_semester=sem_no or 0,
        student_info=student_info,
        student=profile,
    )


# ── Drop Course ──────────────────────────────────────────────
@student_bp.route("/drop-course/<int:course_id>", methods=["POST"])
@student_required
def drop_course(course_id):
    profile = StudentService.get_profile(current_user.id)
    if profile and CourseService.drop_course(profile.id, course_id):
        flash("Course dropped successfully.", "info")
    else:
        flash("Could not drop the course.", "danger")
    return redirect(url_for("student.course_registration"))


# ── Fee Details ───────────────────────────────────────────────
@student_bp.route("/fee")
@student_required
def fee():
    profile = StudentService.get_profile(current_user.id)
    fee_data = StudentService.get_fee_details(profile.id) if profile else {}
    from datetime import datetime
    voucher_id = f"V-{profile.roll_no}" if profile else "V-UNKNOWN"
    current_date = datetime.now().strftime("%Y-%m-%d")
    return render_template(
        "student/fee_details.html",
        fee=fee_data,
        student=profile,
        voucher_id=voucher_id,
        current_date=current_date,
    )


# ── Admit Card ────────────────────────────────────────────────
@student_bp.route("/admit-card")
@student_required
def admit_card():
    profile = StudentService.get_profile(current_user.id)
    courses = StudentService.get_admit_card(profile.id) if profile else []
    return render_template("student/admit_card.html", courses=courses, student=profile)


# ── Timetable ────────────────────────────────────────────────
@student_bp.route("/timetable")
@student_required
def timetable():
    profile = StudentService.get_profile(current_user.id)
    schedule = TimetableService.get_student_schedule(profile.id) if profile else {}
    total_classes = sum(len(v) for v in schedule.values()) if schedule else 0
    total_hours = 0.0
    course_codes = set()
    for day_items in schedule.values():
        for item in day_items:
            try:
                if item.get("course_code"):
                    course_codes.add(item["course_code"])
                start = str(item["start_time"]).split(":")
                end = str(item["end_time"]).split(":")
                start_h = int(start[0]) + int(start[1]) / 60
                end_h = int(end[0]) + int(end[1]) / 60
                total_hours += max(0, end_h - start_h)
            except Exception:
                continue
    statistics = {
        "total_classes": total_classes,
        "total_hours": round(total_hours, 1),
        "total_courses": len(course_codes),
    }
    return render_template(
        "student/timetable.html",
        schedule=schedule,
        student=profile,
        statistics=statistics,
    )


# ── Study Plan ────────────────────────────────────────────────
@student_bp.route("/study-plan")
@student_required
def study_plan():
    profile = StudentService.get_profile(current_user.id)
    enrolled = StudentService.get_enrolled_courses(profile.id) if profile else []
    return render_template("student/study_plan.html", courses=enrolled, student=profile)
