"""PassedCourse model — records courses a student has completed with a grade."""

from app.extensions import db


class PassedCourse(db.Model):
    __tablename__ = "passed_courses"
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
    grade = db.Column(db.String(5), nullable=False)

    # ── relationships ─────────────────────────────────────────────────
    student = db.relationship("Student", back_populates="passed_courses")
    course = db.relationship("Course", backref="passed_records", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<PassedCourse student_id={self.student_id} "
            f"course_id={self.course_id} grade={self.grade!r}>"
        )
