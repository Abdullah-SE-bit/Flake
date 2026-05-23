"""TeacherCourse association model — many-to-many between teachers & courses."""

from app.extensions import db


class TeacherCourse(db.Model):
    __tablename__ = "teacher_courses"
    __table_args__ = (
        db.UniqueConstraint("teacher_id", "course_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=False
    )
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=False
    )

    # ── relationships ─────────────────────────────────────────────────
    teacher = db.relationship(
        "Teacher",
        backref=db.backref("teacher_course_links", overlaps="courses,teachers"),
        lazy="joined",
        overlaps="courses,teachers",
    )
    course = db.relationship(
        "Course",
        backref=db.backref("teacher_course_links", overlaps="courses,teachers"),
        lazy="joined",
        overlaps="courses,teachers",
    )

    def __repr__(self) -> str:
        return (
            f"<TeacherCourse teacher_id={self.teacher_id} "
            f"course_id={self.course_id}>"
        )
