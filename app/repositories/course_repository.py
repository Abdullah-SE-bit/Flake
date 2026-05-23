"""Course repository."""

from app.models.course import Course
from app.repositories.base_repository import BaseRepository


class CourseRepository(BaseRepository):
    model = Course

    @classmethod
    def get_by_code(cls, course_code: str):
        return cls.first(course_code=course_code)

    @classmethod
    def get_by_semester(cls, semester: int):
        return cls.filter_by(semester=semester)

    @classmethod
    def get_by_department(cls, department_id: int):
        return cls.filter_by(department_id=department_id)
