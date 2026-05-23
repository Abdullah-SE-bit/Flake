"""User repository."""

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):
    model = User

    @classmethod
    def get_by_username(cls, username: str):
        return cls.first(username=username)

    @classmethod
    def get_active(cls, username: str):
        return cls.model.query.filter_by(username=username, is_active=True).first()
