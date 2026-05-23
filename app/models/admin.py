"""Admin model — lightweight admin profile linked to a User account."""

from app.extensions import db


class Admin(db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False
    )
    admin_code = db.Column(db.String(20), unique=True, nullable=False)

    # ── relationships ─────────────────────────────────────────────────
    user = db.relationship("User", back_populates="admin", uselist=False)

    def __repr__(self) -> str:
        return f"<Admin {self.admin_code}>"
