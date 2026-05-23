"""Teacher model — instructor profile linked to a User account."""

from app.extensions import db


class Teacher(db.Model):
    __tablename__ = "teachers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False
    )
    teacher_code = db.Column(
        db.String(30), unique=True, nullable=False
    )  # e.g. 'T-M-SE-CS-1001'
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
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))

    # ── relationships ─────────────────────────────────────────────────
    user = db.relationship("User", back_populates="teacher", uselist=False)
    department = db.relationship("Department", backref="teachers", lazy="joined")
    courses = db.relationship(
        "Course",
        secondary="teacher_courses",
        back_populates="teachers",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<Teacher {self.teacher_code} – {self.name}>"
