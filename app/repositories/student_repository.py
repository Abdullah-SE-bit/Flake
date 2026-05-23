"""Student repository."""

from app.models.student import Student
from app.repositories.base_repository import BaseRepository


class StudentRepository(BaseRepository):
    model = Student

    @classmethod
    def get_by_roll_no(cls, roll_no: str):
        return cls.first(roll_no=roll_no)

    @classmethod
    def get_by_user_id(cls, user_id: int):
        return cls.first(user_id=user_id)

    @classmethod
    def get_by_department(cls, department_id: int):
        return cls.filter_by(department_id=department_id)

    @classmethod
    def get_by_batch(cls, batch_id: int):
        return cls.filter_by(batch_id=batch_id)

    @classmethod
    def get_by_section(cls, section_id: int):
        return cls.filter_by(section_id=section_id)

    @classmethod
    def search(cls, department_id=None, batch_id=None, section_id=None):
        q = cls.model.query
        if department_id:
            q = q.filter_by(department_id=department_id)
        if batch_id:
            q = q.filter_by(batch_id=batch_id)
        if section_id:
            q = q.filter_by(section_id=section_id)
        return q.all()
