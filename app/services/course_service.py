"""
Course service — registration, prerequisite checking, retakes.
"""

from __future__ import annotations

from app.extensions import db
from app.models import Course, Enrollment, PassedCourse


class CourseService:
    """Business logic for course registration and management."""

    @staticmethod
    def get_available_courses(student_id: int, semester: int | None = None) -> list[dict]:
        """Return courses available for registration.

        Filters out already-passed and currently-enrolled courses.
        Optionally filters by semester.
        """
        # Courses the student already passed
        passed_ids = {
            pc.course_id for pc in
            PassedCourse.query.filter_by(student_id=student_id).all()
        }
        # Courses currently enrolled
        enrolled_ids = {
            e.course_id for e in
            Enrollment.query.filter_by(student_id=student_id, status="active").all()
        }

        q = Course.query
        if semester:
            q = q.filter_by(semester=semester)

        result = []
        for c in q.all():
            if c.id in enrolled_ids:
                continue
            if c.id in passed_ids:
                continue

            # Check prerequisite
            prereq_met = True
            prereq_name = None
            prereq_code = None
            if c.prerequisite_id:
                prereq_met = c.prerequisite_id in passed_ids
                prereq_course = Course.query.get(c.prerequisite_id)
                prereq_name = prereq_course.course_name if prereq_course else None
                prereq_code = prereq_course.course_code if prereq_course else None

            result.append({
                "course_id": c.id,
                "course_code": c.course_code,
                "course_name": c.course_name,
                "credit_hours": c.credit_hours,
                "semester": c.semester,
                "prerequisite_met": prereq_met,
                "prerequisite_name": prereq_name,
                "prerequisite_code": prereq_code,
            })

        return result

    @staticmethod
    def get_retake_courses(student_id: int) -> list[dict]:
        """Return courses the student failed (grade F) and can retake."""
        failed = PassedCourse.query.filter_by(
            student_id=student_id, grade="F"
        ).all()
        return [
            {
                "course_id": pc.course.id,
                "course_code": pc.course.course_code,
                "course_name": pc.course.course_name,
                "credit_hours": pc.course.credit_hours,
            }
            for pc in failed if pc.course
        ]

    @staticmethod
    def register_courses(student_id: int, course_ids: list[int]) -> None:
        """Register a student for multiple courses atomically."""
        try:
            for course_id in course_ids:
                existing = Enrollment.query.filter_by(
                    student_id=student_id, course_id=course_id, status="active"
                ).first()
                if existing:
                    continue
                db.session.add(Enrollment(
                    student_id=student_id, course_id=course_id, status="active"
                ))
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def drop_course(student_id: int, course_id: int) -> bool:
        """Drop an active enrollment. Returns True if dropped."""
        enrollment = Enrollment.query.filter_by(
            student_id=student_id, course_id=course_id, status="active"
        ).first()
        if not enrollment:
            return False
        enrollment.status = "dropped"
        db.session.commit()
        return True
