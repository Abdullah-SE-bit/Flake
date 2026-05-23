"""Marks models — assessment items and student scores."""

from sqlalchemy.sql import func

from app.extensions import db


class MarkItem(db.Model):
    __tablename__ = "mark_items"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=False
    )
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=False
    )
    category = db.Column(
        db.String(30), nullable=False
    )  # Assignment | Quiz | Sessional-I | Sessional-II | Project | Final Exam
    item_no = db.Column(db.Integer, default=1)
    title = db.Column(db.String(100))
    total_marks = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.now())

    # ── relationships ─────────────────────────────────────────────────
    course = db.relationship("Course", backref="mark_items", lazy="joined")
    teacher = db.relationship("Teacher", backref="mark_items", lazy="joined")
    student_marks = db.relationship(
        "StudentMark", back_populates="mark_item", lazy="dynamic"
    )

    def __repr__(self) -> str:
        return (
            f"<MarkItem {self.category} #{self.item_no} "
            f"course_id={self.course_id}>"
        )


class StudentMark(db.Model):
    __tablename__ = "student_marks"
    __table_args__ = (
        db.UniqueConstraint("mark_item_id", "student_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    mark_item_id = db.Column(
        db.Integer, db.ForeignKey("mark_items.id"), nullable=False
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id"), nullable=False
    )
    obtained = db.Column(db.Integer, nullable=True)

    # ── relationships ─────────────────────────────────────────────────
    mark_item = db.relationship("MarkItem", back_populates="student_marks")
    student = db.relationship("Student", backref="student_marks", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<StudentMark item_id={self.mark_item_id} "
            f"student_id={self.student_id} obtained={self.obtained}>"
        )
