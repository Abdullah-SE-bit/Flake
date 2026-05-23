"""Announcement repository."""

from app.models.announcement import (
    Announcement, AnnouncementAttachment,
    AnnouncementComment, AnnouncementSubmission,
)
from app.repositories.base_repository import BaseRepository


class AnnouncementRepository(BaseRepository):
    model = Announcement

    @classmethod
    def get_for_student(cls, batch_id=None, department_id=None, section_id=None):
        q = cls.model.query.filter(
            cls.model.audience_role.in_(["student", "all"])
        )
        if batch_id:
            q = q.filter(
                (cls.model.batch_id == batch_id) | (cls.model.batch_id.is_(None))
            )
        if department_id:
            q = q.filter(
                (cls.model.department_id == department_id) | (cls.model.department_id.is_(None))
            )
        if section_id:
            q = q.filter(
                (cls.model.section_id == section_id) | (cls.model.section_id.is_(None))
            )
        return q.order_by(cls.model.created_at.desc()).all()

    @classmethod
    def get_for_teacher(cls):
        return cls.model.query.filter(
            cls.model.audience_role.in_(["teacher", "all"])
        ).order_by(cls.model.created_at.desc()).all()

    @classmethod
    def get_by_creator(cls, user_id: int):
        return cls.model.query.filter_by(created_by_id=user_id)\
            .order_by(cls.model.created_at.desc()).all()


class AnnouncementAttachmentRepository(BaseRepository):
    model = AnnouncementAttachment


class AnnouncementCommentRepository(BaseRepository):
    model = AnnouncementComment

    @classmethod
    def get_by_announcement(cls, announcement_id: int):
        return cls.model.query.filter_by(announcement_id=announcement_id)\
            .order_by(cls.model.created_at.asc()).all()


class AnnouncementSubmissionRepository(BaseRepository):
    model = AnnouncementSubmission

    @classmethod
    def get_by_announcement(cls, announcement_id: int):
        return cls.filter_by(announcement_id=announcement_id)

    @classmethod
    def get_by_student(cls, student_id: int, announcement_id: int):
        return cls.model.query.filter_by(
            student_id=student_id, announcement_id=announcement_id
        ).first()
