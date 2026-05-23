"""Attendance models — session + per-student attendance records."""

from app.extensions import db


class AttendanceSession(db.Model):
    __tablename__ = "attendance_sessions"
    __table_args__ = (
        db.UniqueConstraint(
            "course_id", "session_date", "class_no",
            name="uq_attendance_session",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=False
    )
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=False
    )
    session_date = db.Column(db.Date, nullable=False)
    class_no = db.Column(db.Integer, nullable=False)

    # ── relationships ─────────────────────────────────────────────────
    course = db.relationship("Course", backref="attendance_sessions", lazy="joined")
    teacher = db.relationship("Teacher", backref="attendance_sessions", lazy="joined")
    records = db.relationship(
        "AttendanceRecord", back_populates="session", lazy="dynamic"
    )

    def __repr__(self) -> str:
        return (
            f"<AttendanceSession course_id={self.course_id} "
            f"date={self.session_date} class_no={self.class_no}>"
        )


class AttendanceRecord(db.Model):
    __tablename__ = "attendance_records"
    __table_args__ = (
        db.UniqueConstraint("session_id", "student_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("attendance_sessions.id"), nullable=False
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id"), nullable=False
    )
    status = db.Column(db.String(1), nullable=False)  # P | A | L

    # ── relationships ─────────────────────────────────────────────────
    session = db.relationship("AttendanceSession", back_populates="records")
    student = db.relationship("Student", backref="attendance_records", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<AttendanceRecord session_id={self.session_id} "
            f"student_id={self.student_id} status={self.status!r}>"
        )
