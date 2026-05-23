"""
FLAKE Student Portal  Data Seeder
===================================

Reads the Excel files from ``data/`` and populates the normalized
database schema.  Replaces the old ``create_db.py``.

Usage::

    python database/seed.py
"""

from __future__ import annotations

import os
import re
import sys

# Allow running from the project root:  python database/seed.py
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bcrypt
import pandas as pd
from sqlalchemy import text

from app import create_app
from app.extensions import db
from app.models import (
    User, Department, Batch, Section, Semester, Student, Teacher, Admin,
    Course, TeacherCourse, Enrollment, PassedCourse,
    AttendanceSession, AttendanceRecord,
)


#  lookup maps 
DEGREE_MAP = {
    "SE": "Software Engineering",
    "AI": "Artificial Intelligence",
    "DS": "Data Science",
    "CY": "Cyber Security",
}

BATCH_TO_SEM = {"22": 7, "23": 5, "24": 3, "25": 1}

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DB_DIR = os.path.dirname(__file__)


#  helpers 
def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _last_digits(value: str, n: int = 4) -> str:
    digits = re.findall(r"\d+", str(value))
    return digits[-1][-n:] if digits else value[-n:]


def _parse_roll_no(roll_no: str):
    """Return (campus, batch_code, dept_code, section, number) or Nones."""
    m = re.match(
        r"^([A-Z])-(\d{2})_([A-Z]{2,4})-([A-Z])-(\d+)$",
        roll_no.strip(), re.IGNORECASE,
    )
    if m:
        return m.group(1).upper(), m.group(2), m.group(3).upper(), m.group(4).upper(), m.group(5)
    return None, None, None, None, None


def _excel(name: str) -> str:
    return os.path.join(DATA_DIR, name)


#  seeders 

def seed_departments():
    print("   Seeding departments ")
    for code, name in DEGREE_MAP.items():
        if not Department.query.filter_by(code=code).first():
            db.session.add(Department(code=code, name=name))
    db.session.flush()


def seed_sections():
    print("   Seeding sections ")
    for letter in ("A", "B", "C"):
        if not Section.query.filter_by(name=letter).first():
            db.session.add(Section(name=letter))
    db.session.flush()


def seed_batches_and_semesters():
    print("   Seeding batches & semesters ")
    for code, sem_no in BATCH_TO_SEM.items():
        year = 2000 + int(code)
        batch = Batch.query.filter_by(code=code).first()
        if not batch:
            batch = Batch(code=code, year=year)
            db.session.add(batch)
            db.session.flush()
        # Create current semester for this batch
        if not Semester.query.filter_by(batch_id=batch.id, number=sem_no).first():
            db.session.add(Semester(
                number=sem_no, batch_id=batch.id, is_current=True,
            ))
    db.session.flush()


def seed_students():
    path = _excel("students.xlsx")
    if not os.path.exists(path):
        print("    students.xlsx not found  skipping")
        return
    print("   Seeding students ")
    df = pd.read_excel(path)
    count = 0
    for _, r in df.iterrows():
        roll_no = str(r["Roll_No"]).strip()
        if Student.query.filter_by(roll_no=roll_no).first():
            continue

        campus, batch_code, dept_code, section_letter, number = _parse_roll_no(roll_no)

        # Resolve FKs
        batch = Batch.query.filter_by(code=batch_code).first() if batch_code else None
        dept = Department.query.filter_by(code=dept_code).first() if dept_code else None
        sec = Section.query.filter_by(name=section_letter).first() if section_letter else None

        # Create user
        pwd = _last_digits(roll_no)
        user = User(
            username=roll_no,
            password_hash=_hash_password(pwd),
            role="student",
        )
        db.session.add(user)
        db.session.flush()

        # Create student
        student = Student(
            user_id=user.id,
            roll_no=roll_no,
            name=str(r.get("Name", "")),
            gender=str(r.get("Gender", "")) if pd.notna(r.get("Gender")) else None,
            cnic=str(r.get("CNIC", "")) if pd.notna(r.get("CNIC")) else None,
            email=str(r.get("Email", "")) if pd.notna(r.get("Email")) else None,
            mobile_no=str(r.get("Mobile_No", "")) if pd.notna(r.get("Mobile_No")) else None,
            current_address=str(r.get("Current_Address", "")) if pd.notna(r.get("Current_Address")) else None,
            permanent_address=str(r.get("Permanent_Address", "")) if pd.notna(r.get("Permanent_Address")) else None,
            home_phone=str(r.get("Home_Phone", "")) if pd.notna(r.get("Home_Phone")) else None,
            postal_code=str(r.get("Postal_Code", "")) if pd.notna(r.get("Postal_Code")) else None,
            batch_id=batch.id if batch else None,
            department_id=dept.id if dept else None,
            section_id=sec.id if sec else None,
        )
        # Handle DOB
        if pd.notna(r.get("DOB")):
            try:
                student.dob = pd.to_datetime(r["DOB"]).date()
            except Exception:
                pass

        db.session.add(student)
        count += 1
        if count % 100 == 0:
            db.session.flush()
            print(f"     {count} students")

    db.session.flush()
    print(f"     {count} students seeded")


def seed_teachers():
    path = _excel("teachers.xlsx")
    if not os.path.exists(path):
        print("    teachers.xlsx not found  skipping")
        return
    print("   Seeding teachers ")
    df = pd.read_excel(path)
    count = 0
    for _, r in df.iterrows():
        tid = str(r["Teacher_ID"]).strip()
        if Teacher.query.filter_by(teacher_code=tid).first():
            continue

        dept_name = str(r.get("Department", "")).strip()
        dept = Department.query.filter_by(code=dept_name).first()

        pwd = _last_digits(tid)
        user = User(
            username=tid,
            password_hash=_hash_password(pwd),
            role="teacher",
        )
        db.session.add(user)
        db.session.flush()

        teacher = Teacher(
            user_id=user.id,
            teacher_code=tid,
            name=str(r.get("Name", "")),
            gender=str(r.get("Gender", "")) if pd.notna(r.get("Gender")) else None,
            cnic=str(r.get("CNIC", "")) if pd.notna(r.get("CNIC")) else None,
            email=str(r.get("Email", "")) if pd.notna(r.get("Email")) else None,
            mobile_no=str(r.get("Mobile_No", "")) if pd.notna(r.get("Mobile_No")) else None,
            current_address=str(r.get("Current_Address", "")) if pd.notna(r.get("Current_Address")) else None,
            permanent_address=str(r.get("Permanent_Address", "")) if pd.notna(r.get("Permanent_Address")) else None,
            home_phone=str(r.get("Home_Phone", "")) if pd.notna(r.get("Home_Phone")) else None,
            postal_code=str(r.get("Postal_Code", "")) if pd.notna(r.get("Postal_Code")) else None,
            department_id=dept.id if dept else None,
        )
        if pd.notna(r.get("DOB")):
            try:
                teacher.dob = pd.to_datetime(r["DOB"]).date()
            except Exception:
                pass

        db.session.add(teacher)
        count += 1

    db.session.flush()
    print(f"     {count} teachers seeded")


def seed_admin():
    print("   Seeding default admin ")
    if not User.query.filter_by(username="A123").first():
        user = User(
            username="A123",
            password_hash=_hash_password("A123"),
            role="admin",
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(Admin(user_id=user.id, admin_code="A123"))
        db.session.flush()
        print("     Admin A123 created")
    else:
        print("      Admin A123 already exists")


def seed_courses():
    path = _excel("courses.xlsx")
    if not os.path.exists(path):
        print("    courses.xlsx not found  skipping")
        return
    print("   Seeding courses ")
    df = pd.read_excel(path)
    prereq_map = {}  # course_code -> prerequisite_course_code

    for _, r in df.iterrows():
        code = str(r["Course_Code"]).strip()
        if Course.query.filter_by(course_code=code).first():
            continue

        # Determine semester from code: first digit after '-'
        parts = code.split("-")
        sem_digit = parts[1][0] if len(parts) > 1 and parts[1] else "0"
        semester = 1 if sem_digit == "0" else (int(sem_digit) if sem_digit.isdigit() else 1)

        # Department from prefix
        prefix = parts[0].upper() if parts else "CS"
        # Map known prefixes to department codes
        prefix_to_dept = {"CS": "SE", "CL": "SE", "MT": "SE", "SS": "SE",
                          "SE": "SE", "AI": "AI", "DS": "DS", "CY": "CY"}
        dept_code = prefix_to_dept.get(prefix, "SE")
        dept = Department.query.filter_by(code=dept_code).first()

        course = Course(
            course_code=code,
            course_name=str(r.get("Course_Name", "")),
            credit_hours=int(r.get("Credit_Hr", 3)),
            semester=semester,
            department_id=dept.id if dept else None,
        )
        db.session.add(course)

        # Store prerequisite for second pass
        prereq = r.get("Prerequsite") or r.get("Prerequisite")
        if pd.notna(prereq) and str(prereq).strip():
            prereq_map[code] = str(prereq).strip()

    db.session.flush()

    # Second pass: resolve prerequisite FKs
    for code, prereq_code in prereq_map.items():
        course = Course.query.filter_by(course_code=code).first()
        prereq = Course.query.filter_by(course_code=prereq_code).first()
        if course and prereq:
            course.prerequisite_id = prereq.id

    db.session.flush()
    print(f"     {len(df)} courses seeded ({len(prereq_map)} with prerequisites)")


def seed_teacher_courses():
    """Link teachers to courses based on the Course_Code in teachers.xlsx."""
    path = _excel("teachers.xlsx")
    if not os.path.exists(path):
        return
    print("   Seeding teacher-course links ")
    df = pd.read_excel(path)
    count = 0
    for _, r in df.iterrows():
        tid = str(r["Teacher_ID"]).strip()
        cc = str(r.get("Course_Code", "")).strip()
        if not cc:
            continue

        teacher = Teacher.query.filter_by(teacher_code=tid).first()
        course = Course.query.filter_by(course_code=cc).first()
        if teacher and course:
            existing = TeacherCourse.query.filter_by(
                teacher_id=teacher.id, course_id=course.id
            ).first()
            if not existing:
                db.session.add(TeacherCourse(
                    teacher_id=teacher.id, course_id=course.id
                ))
                count += 1

    db.session.flush()
    print(f"     {count} teacher-course links created")


def seed_enrollments():
    path = _excel("enrollments.xlsx")
    if not os.path.exists(path):
        print("    enrollments.xlsx not found  skipping")
        return
    print("   Seeding enrollments ")
    df = pd.read_excel(path)
    count = 0
    for _, r in df.iterrows():
        roll = str(r["Roll_No"]).strip()
        cc = str(r["Course_Code"]).strip()
        student = Student.query.filter_by(roll_no=roll).first()
        course = Course.query.filter_by(course_code=cc).first()
        if student and course:
            existing = Enrollment.query.filter_by(
                student_id=student.id, course_id=course.id
            ).first()
            if not existing:
                db.session.add(Enrollment(
                    student_id=student.id, course_id=course.id, status="active"
                ))
                count += 1

    db.session.flush()
    print(f"     {count} enrollments seeded")


def seed_passed_courses():
    path = _excel("passed_courses.xlsx")
    if not os.path.exists(path):
        print("    passed_courses.xlsx not found  skipping")
        return
    print("   Seeding passed courses ")
    df = pd.read_excel(path)
    count = 0
    for _, r in df.iterrows():
        roll = str(r["Roll_No"]).strip()
        cc = str(r["Course_Code"]).strip()
        grade = str(r.get("Grade", "")).strip()
        student = Student.query.filter_by(roll_no=roll).first()
        course = Course.query.filter_by(course_code=cc).first()
        if student and course:
            existing = PassedCourse.query.filter_by(
                student_id=student.id, course_id=course.id
            ).first()
            if not existing:
                db.session.add(PassedCourse(
                    student_id=student.id, course_id=course.id, grade=grade
                ))
                count += 1

    db.session.flush()
    print(f"     {count} passed-course records seeded")


def seed_attendance():
    path = _excel("attendance.xlsx")
    if not os.path.exists(path):
        print("    attendance.xlsx not found  skipping")
        return
    print("   Seeding attendance ")
    df = pd.read_excel(path)

    if df.empty:
        print("     attendance.xlsx has no rows  skipping")
        return

    # Normalize column names and map variants to the expected schema.
    df.columns = [str(c).strip() for c in df.columns]

    def _norm_col(name: str) -> str:
        return re.sub(r"[^a-z0-9]", "", str(name).lower())

    normalized = {_norm_col(c): c for c in df.columns}

    def _pick(candidates: list[str]) -> str | None:
        for cand in candidates:
            key = _norm_col(cand)
            if key in normalized:
                return normalized[key]
        return None

    col_course = _pick(["Course_Code", "Course Code", "Course", "CourseCode"])
    col_date = _pick(["Date", "Session Date", "Class Date", "Attendance Date"])
    col_class = _pick(["Class_No", "Class No", "Class", "Class Number"])
    col_roll = _pick(["Roll_No", "Roll No", "Student_ID", "Student Id", "Student"])
    col_att = _pick(["Attendance", "Status", "Present", "Att_Status", "Attendance Status"])

    missing = [
        name for name, col in {
            "Course_Code": col_course,
            "Date": col_date,
            "Class_No": col_class,
            "Roll_No": col_roll,
            "Attendance": col_att,
        }.items() if col is None
    ]

    if missing:
        print(
            "     attendance.xlsx missing columns: "
            f"{', '.join(missing)}  found: {list(df.columns)}"
        )
        return

    df = df.rename(columns={
        col_course: "Course_Code",
        col_date: "Date",
        col_class: "Class_No",
        col_roll: "Roll_No",
        col_att: "Attendance",
    })

    # Clean up essential fields.
    df = df[df["Course_Code"].notna() & df["Roll_No"].notna() & df["Date"].notna()]
    df["Class_No"] = pd.to_numeric(df["Class_No"], errors="coerce").fillna(1).astype(int)

    sessions_created = 0
    records_created = 0

    # Group rows by (Course_Code, Date, Class_No) to create sessions
    grouped = df.groupby(["Course_Code", "Date", "Class_No"])

    for (cc, date_val, class_no), group in grouped:
        cc = str(cc).strip()
        course = Course.query.filter_by(course_code=cc).first()
        if not course:
            continue

        # Find a teacher for this course
        tc = TeacherCourse.query.filter_by(course_id=course.id).first()
        teacher_id = tc.teacher_id if tc else None
        if not teacher_id:
            continue

        # Normalize date
        try:
            session_date = pd.to_datetime(date_val).date()
        except Exception:
            session_date_str = str(date_val).split(" ")[0]
            try:
                session_date = pd.to_datetime(session_date_str).date()
            except Exception:
                continue

        # Get or create session
        session = AttendanceSession.query.filter_by(
            course_id=course.id,
            session_date=session_date,
            class_no=int(class_no),
        ).first()

        if not session:
            session = AttendanceSession(
                course_id=course.id,
                teacher_id=teacher_id,
                session_date=session_date,
                class_no=int(class_no),
            )
            db.session.add(session)
            db.session.flush()
            sessions_created += 1

        # Create records for each student
        for _, row in group.iterrows():
            roll = str(row["Roll_No"]).strip()
            student = Student.query.filter_by(roll_no=roll).first()
            if not student:
                continue

            existing = AttendanceRecord.query.filter_by(
                session_id=session.id, student_id=student.id
            ).first()
            if existing:
                continue

            raw = str(row.get("Attendance", "")).strip().lower()
            if raw in ("present", "p", "1"):
                status = "P"
            elif raw in ("absent", "a", "0"):
                status = "A"
            elif raw in ("leave", "l"):
                status = "L"
            else:
                status = "P"

            db.session.add(AttendanceRecord(
                session_id=session.id, student_id=student.id, status=status
            ))
            records_created += 1

    db.session.flush()
    print(f"     {sessions_created} sessions, {records_created} records seeded")


def apply_sql_files():
    """Execute the raw SQL files for triggers, views, and indexes."""
    print("   Applying SQL features ")
    for filename in ("indexes.sql", "views.sql", "triggers.sql"):
        path = os.path.join(DB_DIR, filename)
        if not os.path.exists(path):
            print(f"      {filename} not found  skipping")
            continue
        with open(path, "r", encoding="utf-8") as f:
            sql_content = f.read()
        # SQLite needs executescript to handle trigger bodies with semicolons.
        if db.engine.dialect.name == "sqlite":
            try:
                db.session.connection().connection.executescript(sql_content)
                print(f"     {filename} applied")
            except Exception as e:
                print(f"      {filename}: {e}")
        else:
            # Fallback for other engines: execute each statement separately.
            for stmt in sql_content.split(";"):
                stmt = stmt.strip()
                if stmt and not stmt.startswith("--"):
                    try:
                        db.session.execute(text(stmt))
                    except Exception as e:
                        # Some triggers/views may already exist; that's fine
                        print(f"      {filename}: {e}")
            print(f"     {filename} applied")
    db.session.commit()


#  main 
def main():
    print("=" * 60)
    print(" FLAKE Student Portal  Database Seeder")
    print("=" * 60)

    app = create_app("development")

    with app.app_context():
        print("\n  Creating all tables ")
        db.create_all()

        print("\n Seeding lookup tables ")
        seed_departments()
        seed_sections()
        seed_batches_and_semesters()
        db.session.commit()

        print("\n Seeding users & profiles ")
        seed_admin()
        seed_students()
        seed_teachers()
        db.session.commit()

        print("\n Seeding academic data ")
        seed_courses()
        seed_teacher_courses()
        db.session.commit()

        print("\n Seeding transactional data ")
        seed_enrollments()
        seed_passed_courses()
        seed_attendance()
        db.session.commit()

        print("\n Applying database features ")
        apply_sql_files()

        # Summary
        print("\n" + "=" * 60)
        print(" Summary:")
        print(f"   Departments : {Department.query.count()}")
        print(f"   Batches     : {Batch.query.count()}")
        print(f"   Sections    : {Section.query.count()}")
        print(f"   Students    : {Student.query.count()}")
        print(f"   Teachers    : {Teacher.query.count()}")
        print(f"   Courses     : {Course.query.count()}")
        print(f"   Enrollments : {Enrollment.query.count()}")
        print(f"   Passed      : {PassedCourse.query.count()}")
        print(f"   Att Sessions: {AttendanceSession.query.count()}")
        print(f"   Att Records : {AttendanceRecord.query.count()}")
        print("=" * 60)
        print(" Database seeded successfully!")


if __name__ == "__main__":
    main()
