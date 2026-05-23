"""
Authentication service — login, password management, session handling.
"""

from __future__ import annotations
from flask_login import login_user, logout_user

from app.extensions import db
from app.models import User


class AuthService:
    """Handles all authentication-related business logic."""

    @staticmethod
    def authenticate(username: str, password: str) -> User | None:
        """Validate credentials and return the User if successful."""
        user = User.query.filter_by(username=username, is_active=True).first()
        if user and user.check_password(password):
            return user
        return None

    @staticmethod
    def login(user: User, remember: bool = False) -> None:
        """Log the user in via Flask-Login."""
        login_user(user, remember=remember)

    @staticmethod
    def logout() -> None:
        """Log the current user out."""
        logout_user()

    @staticmethod
    def change_password(user: User, old_password: str, new_password: str) -> bool:
        """Change password if old_password is correct. Returns success."""
        if not user.check_password(old_password):
            return False
        user.set_password(new_password)
        db.session.commit()
        return True

    @staticmethod
    def get_profile(user: User) -> dict:
        """Return the role-specific profile for a user."""
        if user.role == "student" and user.student:
            return {"role": "student", "profile": user.student}
        elif user.role == "teacher" and user.teacher:
            return {"role": "teacher", "profile": user.teacher}
        elif user.role == "admin" and user.admin:
            return {"role": "admin", "profile": user.admin}
        return {"role": user.role, "profile": None}
