"""
Teacher service — profile, courses, student lists.
"""

from __future__ import annotations

from app.models import Teacher, TeacherCourse, Course, Enrollment, Student


class TeacherService:
    """Business logic for teacher-facing features."""

    @staticmethod
    def get_profile(user_id: int) -> Teacher | None:
        return Teacher.query.filter_by(user_id=user_id).first()

    @staticmethod
    def get_courses(teacher_id: int) -> list[dict]:
        """Return courses assigned to this teacher."""
        links = TeacherCourse.query.filter_by(teacher_id=teacher_id).all()
        return [
            {
                "course_id": link.course.id,
                "course_code": link.course.course_code,
                "course_name": link.course.course_name,
                "credit_hours": link.course.credit_hours,
            }
            for link in links if link.course
        ]

    @staticmethod
    def get_students_for_course(course_id: int) -> list[dict]:
        """Return all students actively enrolled in a course."""
        enrollments = Enrollment.query.filter_by(
            course_id=course_id, status="active"
        ).all()
        return [
            {
                "student_id": e.student.id,
                "roll_no": e.student.roll_no,
                "name": e.student.name,
                "email": e.student.email,
            }
            for e in enrollments if e.student
        ]

    @staticmethod
    def teaches_course(teacher_id: int, course_id: int) -> bool:
        """Check if a teacher is assigned to a specific course."""
        return TeacherCourse.query.filter_by(
            teacher_id=teacher_id, course_id=course_id
        ).first() is not None
