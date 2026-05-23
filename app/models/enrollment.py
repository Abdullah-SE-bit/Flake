"""Enrollment model — tracks which students are enrolled in which courses."""

from sqlalchemy.sql import func

from app.extensions import db


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = (
        db.UniqueConstraint("student_id", "course_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id"), nullable=False
    )
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=False
    )
    status = db.Column(
        db.String(20), default="active"
    )  # active | dropped | completed
    enrolled_at = db.Column(db.DateTime, server_default=func.now())

    # ── relationships ─────────────────────────────────────────────────
    student = db.relationship("Student", back_populates="enrollments")
    course = db.relationship("Course", backref="enrollments", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<Enrollment student_id={self.student_id} "
            f"course_id={self.course_id} status={self.status!r}>"
        )
