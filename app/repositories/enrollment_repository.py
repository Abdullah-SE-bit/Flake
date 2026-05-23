"""Enrollment repository."""

from app.models.enrollment import Enrollment
from app.repositories.base_repository import BaseRepository


class EnrollmentRepository(BaseRepository):
    model = Enrollment

    @classmethod
    def get_active_by_student(cls, student_id: int):
        return cls.model.query.filter_by(student_id=student_id, status="active").all()

    @classmethod
    def get_by_course(cls, course_id: int, status="active"):
        return cls.model.query.filter_by(course_id=course_id, status=status).all()

    @classmethod
    def get_active(cls, student_id: int, course_id: int):
        return cls.model.query.filter_by(
            student_id=student_id, course_id=course_id, status="active"
        ).first()

    @classmethod
    def drop(cls, student_id: int, course_id: int):
        enroll = cls.get_active(student_id, course_id)
        if enroll:
            enroll.status = "dropped"
