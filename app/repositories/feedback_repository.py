"""Feedback repository."""

from app.models.feedback import Feedback
from app.repositories.base_repository import BaseRepository


class FeedbackRepository(BaseRepository):
    model = Feedback

    @classmethod
    def get_by_student(cls, student_id: int):
        return cls.filter_by(student_id=student_id)

    @classmethod
    def get_by_course(cls, course_id: int):
        return cls.filter_by(course_id=course_id)

    @classmethod
    def get_by_teacher(cls, teacher_id: int):
        return cls.filter_by(teacher_id=teacher_id)

    @classmethod
    def has_submitted(cls, student_id: int, course_id: int) -> bool:
        return cls.model.query.filter_by(
            student_id=student_id, course_id=course_id
        ).first() is not None

    @classmethod
    def get_by_teacher_and_course(cls, teacher_id: int, course_id: int):
        return cls.model.query.filter_by(
            teacher_id=teacher_id, course_id=course_id
        ).all()
