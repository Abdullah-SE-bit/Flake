"""
Timetable service — schedule retrieval for students and teachers.
"""

from __future__ import annotations

from app.models import TimetableSlot, Student


class TimetableService:
    """Business logic for timetable display."""

    DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    @staticmethod
    def get_teacher_schedule(teacher_id: int) -> dict[str, list[dict]]:
        """Return teacher's schedule grouped by day."""
        slots = TimetableSlot.query.filter_by(teacher_id=teacher_id)\
            .order_by(TimetableSlot.start_time).all()
        schedule: dict[str, list] = {day: [] for day in TimetableService.DAY_ORDER}
        for s in slots:
            day = s.day if s.day in schedule else "Monday"
            schedule[day].append({
                "course_code": s.course.course_code if s.course else "",
                "course_name": s.course.course_name if s.course else "",
                "start_time": s.start_time,
                "end_time": s.end_time,
                "room": s.room,
                "section": s.section.name if s.section else "",
                "class_type": s.class_type,
            })
        return schedule

    @staticmethod
    def get_student_schedule(student_id: int) -> dict[str, list[dict]]:
        """Return student's schedule based on their section."""
        student = Student.query.get(student_id)
        if not student or not student.section_id:
            return {}
        slots = TimetableSlot.query.filter_by(section_id=student.section_id)\
            .order_by(TimetableSlot.start_time).all()
        schedule: dict[str, list] = {day: [] for day in TimetableService.DAY_ORDER}
        for s in slots:
            day = s.day if s.day in schedule else "Monday"
            schedule[day].append({
                "course_code": s.course.course_code if s.course else "",
                "course_name": s.course.course_name if s.course else "",
                "start_time": s.start_time,
                "end_time": s.end_time,
                "room": s.room,
                "teacher": s.teacher.name if s.teacher else "",
                "class_type": s.class_type,
            })
        return schedule
