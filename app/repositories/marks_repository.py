"""Marks repository."""

from app.models.marks import MarkItem, StudentMark
from app.repositories.base_repository import BaseRepository


class MarkItemRepository(BaseRepository):
    model = MarkItem

    @classmethod
    def get_by_course(cls, course_id: int):
        return cls.filter_by(course_id=course_id)

    @classmethod
    def get_by_teacher_course(cls, teacher_id: int, course_id: int):
        return cls.model.query.filter_by(
            teacher_id=teacher_id, course_id=course_id
        ).all()


class StudentMarkRepository(BaseRepository):
    model = StudentMark

    @classmethod
    def get_by_item(cls, mark_item_id: int):
        return cls.filter_by(mark_item_id=mark_item_id)

    @classmethod
    def get_by_student(cls, student_id: int):
        return cls.filter_by(student_id=student_id)

    @classmethod
    def get_mark(cls, mark_item_id: int, student_id: int):
        return cls.model.query.filter_by(
            mark_item_id=mark_item_id, student_id=student_id
        ).first()
