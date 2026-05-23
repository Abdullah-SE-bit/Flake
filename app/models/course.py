"""Course model — academic courses with self-referencing prerequisite."""

from app.extensions import db


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    credit_hours = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    prerequisite_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=True
    )

    # ── relationships ─────────────────────────────────────────────────
    department = db.relationship("Department", backref="courses", lazy="joined")
    prerequisite = db.relationship(
        "Course", remote_side=[id], backref="dependents", lazy="joined"
    )
    teachers = db.relationship(
        "Teacher",
        secondary="teacher_courses",
        back_populates="courses",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<Course {self.course_code} – {self.course_name}>"
