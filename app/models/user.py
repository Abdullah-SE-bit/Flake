"""User model — authentication & role assignment."""

import bcrypt
from flask_login import UserMixin
from sqlalchemy.sql import func

from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(10), nullable=False)  # student | teacher | admin
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=func.now())
    updated_at = db.Column(
        db.DateTime, server_default=func.now(), onupdate=func.now()
    )

    # ── one-to-one relationships ──────────────────────────────────────
    student = db.relationship(
        "Student", back_populates="user", uselist=False, lazy="joined"
    )
    teacher = db.relationship(
        "Teacher", back_populates="user", uselist=False, lazy="joined"
    )
    admin = db.relationship(
        "Admin", back_populates="user", uselist=False, lazy="joined"
    )

    # ── password helpers ──────────────────────────────────────────────
    def set_password(self, password: str) -> None:
        """Hash *password* with bcrypt and store the result."""
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        """Return ``True`` if *password* matches the stored hash."""
        return bcrypt.checkpw(
            password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def __repr__(self) -> str:
        return f"<User {self.username!r} role={self.role}>"
