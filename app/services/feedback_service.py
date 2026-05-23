"""
Feedback service — submit and view course/teacher evaluations.
"""

from __future__ import annotations

from sqlalchemy import text
from app.extensions import db
from app.models import Feedback, Enrollment, TeacherCourse


class FeedbackService:
    """Business logic for the feedback system."""

    @staticmethod
    def get_courses_for_feedback(student_id: int) -> list[dict]:
        """Return courses the student is enrolled in that need feedback."""
        enrollments = Enrollment.query.filter_by(
            student_id=student_id, status="active"
        ).all()
        result = []
        for e in enrollments:
            already_submitted = Feedback.query.filter_by(
                student_id=student_id, course_id=e.course_id
            ).first() is not None

            # Find the teacher for this course
            tc = TeacherCourse.query.filter_by(course_id=e.course_id).first()

            result.append({
                "course_id": e.course_id,
                "course_code": e.course.course_code if e.course else "",
                "course_name": e.course.course_name if e.course else "",
                "teacher_id": tc.teacher_id if tc else None,
                "teacher_name": tc.teacher.name if tc and tc.teacher else "N/A",
                "submitted": already_submitted,
            })
        return result

    @staticmethod
    def submit_feedback(
        student_id: int, course_id: int, teacher_id: int, data: dict
    ) -> Feedback:
        """Submit feedback. Raises if already submitted (trigger will also catch)."""
        feedback = Feedback(
            student_id=student_id,
            course_id=course_id,
            teacher_id=teacher_id,
            teaching_quality=data.get("teaching_quality"),
            course_content=data.get("course_content"),
            difficulty_level=data.get("difficulty_level"),
            teacher_rating=data.get("teacher_rating"),
            classroom_environment=data.get("classroom_environment"),
            assessment_fairness=data.get("assessment_fairness"),
            learning_resources=data.get("learning_resources"),
            course_organization=data.get("course_organization"),
            suggestions=data.get("suggestions"),
        )
        db.session.add(feedback)
        db.session.commit()
        return feedback

    @staticmethod
    def get_teacher_feedback(teacher_id: int) -> list[dict]:
        """Use the summary view for teacher feedback."""
        rows = db.session.execute(
            text("SELECT * FROM v_teacher_feedback_summary WHERE teacher_id = :tid"),
            {"tid": teacher_id},
        ).fetchall()
        return [
            {
                "course_code": r.course_code,
                "course_name": r.course_name,
                "feedback_count": r.feedback_count,
                "avg_teaching_quality": r.avg_teaching_quality,
                "avg_course_content": r.avg_course_content,
                "avg_teacher_rating": r.avg_teacher_rating,
                "avg_difficulty": r.avg_difficulty,
            }
            for r in rows
        ]

    @staticmethod
    def get_all_feedback(course_id: int | None = None, teacher_id: int | None = None):
        """Admin view: get raw feedback records with filters."""
        q = Feedback.query
        if course_id:
            q = q.filter_by(course_id=course_id)
        if teacher_id:
            q = q.filter_by(teacher_id=teacher_id)
        return q.order_by(Feedback.submitted_at.desc()).all()
