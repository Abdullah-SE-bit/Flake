"""Timetable model — weekly schedule slots for teacher/course/section."""

from app.extensions import db


class TimetableSlot(db.Model):
    __tablename__ = "timetable_slots"
    __table_args__ = (
        db.UniqueConstraint(
            "teacher_id", "day", "start_time", name="uq_teacher_slot"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=False
    )
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=False
    )
    day = db.Column(db.String(10), nullable=False)  # Monday–Saturday
    start_time = db.Column(db.String(5), nullable=False)  # HH:MM
    end_time = db.Column(db.String(5), nullable=False)  # HH:MM
    room = db.Column(db.String(30), nullable=False)
    section_id = db.Column(
        db.Integer, db.ForeignKey("sections.id"), nullable=False
    )
    class_type = db.Column(
        db.String(20), nullable=False
    )  # Lecture | Lab | Tutorial

    # ── relationships ─────────────────────────────────────────────────
    teacher = db.relationship("Teacher", backref="timetable_slots", lazy="joined")
    course = db.relationship("Course", backref="timetable_slots", lazy="joined")
    section = db.relationship("Section", backref="timetable_slots", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<TimetableSlot {self.day} {self.start_time}–{self.end_time} "
            f"room={self.room}>"
        )
