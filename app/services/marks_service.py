"""
Marks service — CRUD mark items, enter/edit student scores.
"""

from __future__ import annotations

from app.extensions import db
from app.models import MarkItem, StudentMark, Enrollment


class MarksService:
    """Business logic for the grading system."""

    @staticmethod
    def get_items_for_course(course_id: int, teacher_id: int | None = None) -> list[MarkItem]:
        q = MarkItem.query.filter_by(course_id=course_id)
        if teacher_id:
            q = q.filter_by(teacher_id=teacher_id)
        return q.order_by(MarkItem.category, MarkItem.item_no).all()

    @staticmethod
    def create_item(
        course_id: int, teacher_id: int,
        category: str, title: str, total_marks: int,
        item_no: int = 1,
    ) -> MarkItem:
        item = MarkItem(
            course_id=course_id,
            teacher_id=teacher_id,
            category=category,
            title=title,
            total_marks=total_marks,
            item_no=item_no,
        )
        db.session.add(item)
        db.session.commit()
        return item

    @staticmethod
    def update_item(item_id: int, **kwargs) -> MarkItem | None:
        item = db.session.get(MarkItem, item_id)
        if not item:
            return None
        for k, v in kwargs.items():
            if hasattr(item, k):
                setattr(item, k, v)
        db.session.commit()
        return item

    @staticmethod
    def delete_item(item_id: int) -> bool:
        item = db.session.get(MarkItem, item_id)
        if not item:
            return False
        # Delete associated student marks first
        StudentMark.query.filter_by(mark_item_id=item_id).delete()
        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def get_students_for_marking(mark_item_id: int, course_id: int) -> list[dict]:
        """Return enrolled students with their existing marks (if any)."""
        enrollments = Enrollment.query.filter_by(
            course_id=course_id, status="active"
        ).all()
        result = []
        for e in enrollments:
            existing = StudentMark.query.filter_by(
                mark_item_id=mark_item_id, student_id=e.student_id
            ).first()
            result.append({
                "student_id": e.student_id,
                "roll_no": e.student.roll_no if e.student else "",
                "name": e.student.name if e.student else "",
                "obtained": existing.obtained if existing else None,
                "mark_record_id": existing.id if existing else None,
            })
        return result

    @staticmethod
    def save_marks(mark_item_id: int, marks: list[dict]) -> None:
        """Save or update marks for a mark item.

        Parameters
        ----------
        marks : list[dict]
            Each dict has ``student_id`` and ``obtained``.
        """
        try:
            for entry in marks:
                existing = StudentMark.query.filter_by(
                    mark_item_id=mark_item_id,
                    student_id=entry["student_id"],
                ).first()
                if existing:
                    existing.obtained = entry["obtained"]
                else:
                    db.session.add(StudentMark(
                        mark_item_id=mark_item_id,
                        student_id=entry["student_id"],
                        obtained=entry["obtained"],
                    ))
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def get_student_marks(student_id: int) -> list[dict]:
        """Return all marks for a student grouped by course."""
        marks = StudentMark.query.filter_by(student_id=student_id).all()
        courses: dict[int, dict] = {}
        for m in marks:
            item = m.mark_item
            if not item:
                continue
            cid = item.course_id
            if cid not in courses:
                courses[cid] = {
                    "course_code": item.course.course_code if item.course else "",
                    "course_name": item.course.course_name if item.course else "",
                    "items": [],
                }
            courses[cid]["items"].append({
                "category": item.category,
                "title": item.title,
                "total": item.total_marks,
                "obtained": m.obtained,
                "item_no": item.item_no,
            })
        return list(courses.values())
