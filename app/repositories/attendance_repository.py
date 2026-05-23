"""Attendance repository."""

from app.models.attendance import AttendanceSession, AttendanceRecord
from app.repositories.base_repository import BaseRepository


class AttendanceSessionRepository(BaseRepository):
    model = AttendanceSession

    @classmethod
    def get_by_course(cls, course_id: int):
        return cls.model.query.filter_by(course_id=course_id)\
            .order_by(AttendanceSession.session_date.desc()).all()

    @classmethod
    def get_session(cls, course_id: int, session_date, class_no: int):
        return cls.model.query.filter_by(
            course_id=course_id, session_date=session_date, class_no=class_no
        ).first()


class AttendanceRecordRepository(BaseRepository):
    model = AttendanceRecord

    @classmethod
    def get_by_session(cls, session_id: int):
        return cls.filter_by(session_id=session_id)

    @classmethod
    def get_by_student(cls, student_id: int):
        return cls.filter_by(student_id=student_id)

    @classmethod
    def get_record(cls, session_id: int, student_id: int):
        return cls.model.query.filter_by(
            session_id=session_id, student_id=student_id
        ).first()
