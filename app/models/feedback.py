"""Feedback model — end-of-semester course/teacher evaluations by students."""

from sqlalchemy.sql import func

from app.extensions import db


class Feedback(db.Model):
    __tablename__ = "feedback"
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
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=False
    )

    # ── Likert-scale ratings (1-5) ────────────────────────────────────
    teaching_quality = db.Column(db.Integer)
    course_content = db.Column(db.Integer)
    difficulty_level = db.Column(db.Integer)
    teacher_rating = db.Column(db.Integer)

    # ── categorical fields ────────────────────────────────────────────
    classroom_environment = db.Column(db.String(50))
    assessment_fairness = db.Column(db.String(50))
    learning_resources = db.Column(db.String(50))
    course_organization = db.Column(db.String(50))

    suggestions = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, server_default=func.now())

    # ── relationships ─────────────────────────────────────────────────
    student = db.relationship("Student", back_populates="feedback_submissions")
    course = db.relationship("Course", backref="feedback_entries", lazy="joined")
    teacher = db.relationship("Teacher", backref="feedback_entries", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<Feedback student_id={self.student_id} "
            f"course_id={self.course_id}>"
        )
