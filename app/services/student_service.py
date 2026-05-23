"""
Student service — profile, transcript, fee, admit card.
"""

from __future__ import annotations

from sqlalchemy import text
from app.extensions import db
from app.models import Student, Enrollment, PassedCourse, Course
from app.utils.grade_calculator import grade_to_points, calculate_sgpa


class StudentService:
    """Business logic for student-facing features."""

    @staticmethod
    def get_profile(user_id: int) -> Student | None:
        return Student.query.filter_by(user_id=user_id).first()

    @staticmethod
    def get_enrolled_courses(student_id: int) -> list[dict]:
        """Active enrollments with course details."""
        enrollments = Enrollment.query.filter_by(
            student_id=student_id, status="active"
        ).all()
        return [
            {
                "enrollment_id": e.id,
                "course_id": e.course.id,
                "course_code": e.course.course_code,
                "course_name": e.course.course_name,
                "credit_hours": e.course.credit_hours,
                "semester": e.course.semester,
            }
            for e in enrollments if e.course
        ]

    @staticmethod
    def get_transcript(student_id: int) -> dict:
        """Return transcript data grouped by semester with SGPA/CGPA."""
        rows = db.session.execute(
            text("SELECT * FROM v_student_transcript WHERE student_id = :sid"),
            {"sid": student_id},
        ).fetchall()

        semesters: dict[int, list] = {}
        for row in rows:
            sem = row.semester
            semesters.setdefault(sem, []).append({
                "course_code": row.course_code,
                "course_name": row.course_name,
                "credit_hours": row.credit_hours,
                "grade": row.grade,
                "grade_points": row.grade_points,
            })

        # Compute SGPA per semester and CGPA
        total_credits = 0
        total_weighted = 0.0
        result = {}
        for sem in sorted(semesters):
            courses = semesters[sem]
            sgpa = calculate_sgpa(courses)
            sem_credits = sum(c["credit_hours"] for c in courses)
            total_credits += sem_credits
            total_weighted += sgpa * sem_credits
            result[sem] = {"courses": courses, "sgpa": round(sgpa, 2)}

        cgpa = round(total_weighted / total_credits, 2) if total_credits else 0.0
        return {"semesters": result, "cgpa": cgpa}

    @staticmethod
    def get_fee_details(student_id: int) -> dict:
        """Calculate fee based on enrolled credits (₹10,000/credit hour)."""
        enrollments = Enrollment.query.filter_by(
            student_id=student_id, status="active"
        ).all()
        total_credits = sum(e.course.credit_hours for e in enrollments if e.course)
        rate = 10000
        return {
            "courses": [
                {
                    "course_code": e.course.course_code,
                    "course_name": e.course.course_name,
                    "credit_hours": e.course.credit_hours,
                    "fee": e.course.credit_hours * rate,
                }
                for e in enrollments if e.course
            ],
            "total_credits": total_credits,
            "rate_per_credit": rate,
            "total_fee": total_credits * rate,
        }

    @staticmethod
    def get_admit_card(student_id: int) -> list[dict]:
        """Return enrolled courses for admit card generation."""
        enrollments = Enrollment.query.filter_by(
            student_id=student_id, status="active"
        ).all()
        return [
            {
                "course_code": e.course.course_code,
                "course_name": e.course.course_name,
                "credit_hours": e.course.credit_hours,
            }
            for e in enrollments if e.course
        ]
