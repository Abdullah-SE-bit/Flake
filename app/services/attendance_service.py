"""
Attendance service — take, view, edit attendance sessions.
"""

from __future__ import annotations

from datetime import date as date_type
from app.extensions import db
from app.models import (
    AttendanceSession, AttendanceRecord, Enrollment,
)
from sqlalchemy import text


class AttendanceService:
    """Business logic for attendance management."""

    @staticmethod
    def create_session(
        course_id: int, teacher_id: int,
        session_date: date_type, class_no: int,
        records: list[dict],
    ) -> AttendanceSession:
        """Create an attendance session with records atomically.

        Parameters
        ----------
        records : list[dict]
            Each dict has ``student_id`` (int) and ``status`` ('P'|'A'|'L').
        """
        try:
            session = AttendanceSession(
                course_id=course_id,
                teacher_id=teacher_id,
                session_date=session_date,
                class_no=class_no,
            )
            db.session.add(session)
            db.session.flush()

            for rec in records:
                db.session.add(AttendanceRecord(
                    session_id=session.id,
                    student_id=rec["student_id"],
                    status=rec["status"],
                ))

            db.session.commit()
            return session
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def get_sessions(course_id: int) -> list[AttendanceSession]:
        return AttendanceSession.query.filter_by(course_id=course_id)\
            .order_by(AttendanceSession.session_date.desc()).all()

    @staticmethod
    def get_session_detail(session_id: int) -> dict | None:
        session = db.session.get(AttendanceSession, session_id)
        if not session:
            return None
        records = AttendanceRecord.query.filter_by(session_id=session_id).all()
        return {
            "session": session,
            "records": [
                {
                    "record_id": r.id,
                    "student_id": r.student_id,
                    "roll_no": r.student.roll_no if r.student else None,
                    "name": r.student.name if r.student else None,
                    "status": r.status,
                }
                for r in records
            ],
        }

    @staticmethod
    def update_session(session_id: int, updates: list[dict]) -> None:
        """Update attendance records.

        Parameters
        ----------
        updates : list[dict]
            Each dict has ``record_id`` and ``status``.
        """
        try:
            for upd in updates:
                record = db.session.get(AttendanceRecord, upd["record_id"])
                if record:
                    record.status = upd["status"]
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def get_student_summary(student_id: int) -> list[dict]:
        """Use the v_attendance_summary view for a student."""
        rows = db.session.execute(
            text("SELECT * FROM v_attendance_summary WHERE student_id = :sid"),
            {"sid": student_id},
        ).fetchall()
        return [
            {
                "course_code": r.course_code,
                "course_name": r.course_name,
                "total_classes": r.total_classes,
                "present": r.present_count,
                "absent": r.absent_count,
                "leave": r.leave_count,
                "percentage": r.attendance_pct,
            }
            for r in rows
        ]

    @staticmethod
    def get_next_class_no(course_id: int) -> int:
        """Return the next class number for a course."""
        last = AttendanceSession.query.filter_by(course_id=course_id)\
            .order_by(AttendanceSession.class_no.desc()).first()
        return (last.class_no + 1) if last else 1
