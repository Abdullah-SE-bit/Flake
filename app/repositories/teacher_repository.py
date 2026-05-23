"""Teacher repository."""

from app.models.teacher import Teacher
from app.repositories.base_repository import BaseRepository


class TeacherRepository(BaseRepository):
    model = Teacher

    @classmethod
    def get_by_code(cls, teacher_code: str):
        return cls.first(teacher_code=teacher_code)

    @classmethod
    def get_by_user_id(cls, user_id: int):
        return cls.first(user_id=user_id)

    @classmethod
    def get_by_department(cls, department_id: int):
        return cls.filter_by(department_id=department_id)
