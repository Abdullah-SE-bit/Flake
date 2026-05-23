"""Student model — full student profile linked to a User account."""

from app.extensions import db


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False
    )
    roll_no = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10))
    dob = db.Column(db.Date)
    cnic = db.Column(db.String(20))
    email = db.Column(db.String(100))
    mobile_no = db.Column(db.String(20))
    current_address = db.Column(db.Text)
    permanent_address = db.Column(db.Text)
    home_phone = db.Column(db.String(20))
    postal_code = db.Column(db.String(10))
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id"))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    section_id = db.Column(db.Integer, db.ForeignKey("sections.id"))

    # ── relationships ─────────────────────────────────────────────────
    user = db.relationship("User", back_populates="student", uselist=False)
    batch = db.relationship("Batch", backref="students", lazy="joined")
    department = db.relationship("Department", backref="students", lazy="joined")
    section = db.relationship("Section", backref="students", lazy="joined")
    enrollments = db.relationship(
        "Enrollment", back_populates="student", lazy="dynamic"
    )
    passed_courses = db.relationship(
        "PassedCourse", back_populates="student", lazy="dynamic"
    )
    feedback_submissions = db.relationship(
        "Feedback", back_populates="student", lazy="dynamic"
    )

    # ── properties ────────────────────────────────────────────────────
    @property
    def current_semester(self):
        """Return the active ``Semester`` for this student's batch, or *None*."""
        from app.models.semester import Semester

        return (
            Semester.query
            .filter_by(batch_id=self.batch_id, is_current=True)
            .first()
        )

    def __repr__(self) -> str:
        return f"<Student {self.roll_no} – {self.name}>"
