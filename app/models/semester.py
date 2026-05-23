"""Semester model — each batch has semesters 1-8."""

from app.extensions import db


class Semester(db.Model):
    __tablename__ = "semesters"
    __table_args__ = (
        db.UniqueConstraint("number", "batch_id", name="uq_semester_batch"),
    )

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)  # 1–8
    batch_id = db.Column(
        db.Integer, db.ForeignKey("batches.id"), nullable=False
    )
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    is_current = db.Column(db.Boolean, default=False)

    # ── relationships ─────────────────────────────────────────────────
    batch = db.relationship("Batch", backref="semesters", lazy="joined")

    def __repr__(self) -> str:
        return f"<Semester {self.number} batch_id={self.batch_id}>"
