"""
Teacher Blueprint — all teacher-facing routes.
"""

from datetime import date as date_type
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user

from app.middleware.auth_guard import teacher_required
from app.services.teacher_service import TeacherService
from app.services.attendance_service import AttendanceService
from app.services.marks_service import MarksService
from app.services.timetable_service import TimetableService

teacher_bp = Blueprint("teacher", __name__, url_prefix="/teacher")


# ── Home / Profile ────────────────────────────────────────────
@teacher_bp.route("/home")
@teacher_required
def home():
    profile = TeacherService.get_profile(current_user.id)
    if not profile:
        flash("Teacher profile not found.", "danger")
        return redirect(url_for("auth.landing"))
    courses = TeacherService.get_courses(profile.id)
    return render_template("teacher/home.html", teacher=profile, courses=courses)


# ── Course List ───────────────────────────────────────────────
@teacher_bp.route("/courses")
@teacher_required
def courses():
    profile = TeacherService.get_profile(current_user.id)
    course_list = TeacherService.get_courses(profile.id) if profile else []
    return render_template("teacher/course_list.html", courses=course_list, teacher=profile)


# ── Student List ──────────────────────────────────────────────
@teacher_bp.route("/students")
@teacher_bp.route("/students/<int:course_id>")
@teacher_required
def students(course_id=None):
    profile = TeacherService.get_profile(current_user.id)
    courses = TeacherService.get_courses(profile.id) if profile else []
    students_list = []
    selected_course = None
    if course_id:
        students_list = TeacherService.get_students_for_course(course_id)
        from app.models import Course
        selected_course = Course.query.get(course_id)
    return render_template(
        "teacher/student_list.html",
        courses=courses, students=students_list,
        selected_course=selected_course, teacher=profile,
    )


# ── Attendance: select course ─────────────────────────────────
@teacher_bp.route("/attendance")
@teacher_required
def attendance():
    profile = TeacherService.get_profile(current_user.id)
    courses = TeacherService.get_courses(profile.id) if profile else []
    return render_template("teacher/attendance.html", courses=courses, teacher=profile)


# ── Take Attendance ───────────────────────────────────────────
@teacher_bp.route("/attendance/take/<int:course_id>", methods=["GET", "POST"])
@teacher_required
def take_attendance(course_id):
    profile = TeacherService.get_profile(current_user.id)
    if not profile:
        return redirect(url_for("teacher.home"))

    students_list = TeacherService.get_students_for_course(course_id)
    next_class = AttendanceService.get_next_class_no(course_id)

    if request.method == "POST":
        session_date = request.form.get("date", "")
        try:
            parsed_date = date_type.fromisoformat(session_date)
        except (ValueError, TypeError):
            parsed_date = date_type.today()

        records = []
        for s in students_list:
            status = request.form.get(f"status_{s['student_id']}", "P")
            records.append({"student_id": s["student_id"], "status": status})

        try:
            AttendanceService.create_session(
                course_id=course_id, teacher_id=profile.id,
                session_date=parsed_date, class_no=next_class,
                records=records,
            )
            flash("Attendance recorded successfully!", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("teacher.attendance"))

    from app.models import Course
    course = Course.query.get(course_id)
    return render_template(
        "teacher/take_attendance.html",
        students=students_list,
        course=course,
        class_no=next_class,
        default_date=date_type.today().isoformat(),
        teacher=profile,
    )


# ── View Attendance ───────────────────────────────────────────
@teacher_bp.route("/attendance/view/<int:course_id>")
@teacher_required
def view_attendance(course_id):
    profile = TeacherService.get_profile(current_user.id)
    sessions = AttendanceService.get_sessions(course_id)
    from app.models import Course
    course = Course.query.get(course_id)
    return render_template(
        "teacher/view_attendance.html",
        sessions=sessions, course=course, teacher=profile,
    )


# ── Edit Attendance ───────────────────────────────────────────
@teacher_bp.route("/attendance/edit/<int:session_id>", methods=["GET", "POST"])
@teacher_required
def edit_attendance(session_id):
    profile = TeacherService.get_profile(current_user.id)
    detail = AttendanceService.get_session_detail(session_id)
    if not detail:
        flash("Session not found.", "danger")
        return redirect(url_for("teacher.attendance"))

    if request.method == "POST":
        updates = []
        for rec in detail["records"]:
            new_status = request.form.get(f"status_{rec['record_id']}", rec["status"])
            updates.append({"record_id": rec["record_id"], "status": new_status})
        try:
            AttendanceService.update_session(session_id, updates)
            flash("Attendance updated!", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("teacher.attendance"))

    return render_template(
        "teacher/edit_attendance.html",
        session=detail["session"], records=detail["records"], teacher=profile,
    )


# ── Marks Management ─────────────────────────────────────────
@teacher_bp.route("/marks")
@teacher_required
def marks():
    profile = TeacherService.get_profile(current_user.id)
    courses = TeacherService.get_courses(profile.id) if profile else []
    items_by_course = {}
    for c in courses:
        items = MarksService.get_items_for_course(c["course_id"], profile.id)
        items_by_course[c["course_id"]] = items
    return render_template(
        "teacher/marks.html",
        courses=courses, items_by_course=items_by_course, teacher=profile,
    )


# ── Create Mark Item ──────────────────────────────────────────
@teacher_bp.route("/marks/create/<int:course_id>", methods=["GET", "POST"])
@teacher_required
def create_mark_item(course_id):
    profile = TeacherService.get_profile(current_user.id)
    if request.method == "POST":
        MarksService.create_item(
            course_id=course_id, teacher_id=profile.id,
            category=request.form.get("category", "Assignment"),
            title=request.form.get("title", ""),
            total_marks=int(request.form.get("total_marks", 10)),
            item_no=int(request.form.get("item_no", 1)),
        )
        flash("Mark item created!", "success")
        return redirect(url_for("teacher.marks"))
    from app.models import Course
    course = Course.query.get(course_id)
    return render_template("teacher/create_mark_item.html", course=course, teacher=profile)


# ── Add / Edit Marks ─────────────────────────────────────────
@teacher_bp.route("/marks/add/<int:item_id>", methods=["GET", "POST"])
@teacher_required
def add_marks(item_id):
    profile = TeacherService.get_profile(current_user.id)
    from app.models import MarkItem
    item = MarkItem.query.get(item_id)
    if not item:
        flash("Mark item not found.", "danger")
        return redirect(url_for("teacher.marks"))

    students_marks = MarksService.get_students_for_marking(item_id, item.course_id)

    if request.method == "POST":
        marks_data = []
        for sm in students_marks:
            obtained = request.form.get(f"marks_{sm['student_id']}", "")
            marks_data.append({
                "student_id": sm["student_id"],
                "obtained": int(obtained) if obtained.strip() else None,
            })
        try:
            MarksService.save_marks(item_id, marks_data)
            flash("Marks saved!", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("teacher.marks"))

    return render_template(
        "teacher/add_marks.html",
        item=item, students=students_marks, teacher=profile,
    )


# ── Edit Mark Item ──────────────────────────────────────────
@teacher_bp.route("/marks/edit/<int:item_id>", methods=["GET", "POST"])
@teacher_required
def edit_mark_item(item_id):
    profile = TeacherService.get_profile(current_user.id)
    from app.models import MarkItem
    item = MarkItem.query.get(item_id)
    if not item:
        flash("Mark item not found.", "danger")
        return redirect(url_for("teacher.marks"))

    if request.method == "POST":
        try:
            MarksService.update_item(
                item_id,
                category=request.form.get("category", item.category),
                item_no=int(request.form.get("item_no", item.item_no)),
                title=request.form.get("title", item.title),
                total_marks=int(request.form.get("total_marks", item.total_marks)),
            )
            flash("Mark item updated!", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("teacher.marks"))

    return render_template("teacher/edit_mark_item.html", item=item, teacher=profile)


# ── Delete Mark Item ─────────────────────────────────────────
@teacher_bp.route("/marks/delete/<int:item_id>", methods=["POST"])
@teacher_required
def delete_mark_item(item_id):
    if MarksService.delete_item(item_id):
        flash("Mark item deleted.", "info")
    else:
        flash("Could not delete mark item.", "danger")
    return redirect(url_for("teacher.marks"))


# ── Timetable ────────────────────────────────────────────────
@teacher_bp.route("/timetable")
@teacher_required
def timetable():
    profile = TeacherService.get_profile(current_user.id)
    schedule = TimetableService.get_teacher_schedule(profile.id) if profile else {}
    return render_template("teacher/timetable.html", schedule=schedule, teacher=profile)
