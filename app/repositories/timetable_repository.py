"""Timetable repository."""

from app.models.timetable import TimetableSlot
from app.repositories.base_repository import BaseRepository


class TimetableRepository(BaseRepository):
    model = TimetableSlot

    @classmethod
    def get_by_teacher(cls, teacher_id: int):
        return cls.model.query.filter_by(teacher_id=teacher_id)\
            .order_by(TimetableSlot.day, TimetableSlot.start_time).all()

    @classmethod
    def get_by_section(cls, section_id: int):
        return cls.model.query.filter_by(section_id=section_id)\
            .order_by(TimetableSlot.day, TimetableSlot.start_time).all()

    @classmethod
    def get_by_course(cls, course_id: int):
        return cls.filter_by(course_id=course_id)
