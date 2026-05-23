"""
Announcement service — create, view, comment, submit assignments.
"""

from __future__ import annotations

from app.extensions import db
from app.models import (
    Announcement, AnnouncementAttachment,
    AnnouncementComment, AnnouncementSubmission,
)
from app.utils.file_upload import save_uploaded_file


class AnnouncementService:
    """Business logic for announcements and assignments."""

    @staticmethod
    def create_announcement(
        title: str, body: str, created_by_id: int,
        audience_role: str, ann_type: str = "text",
        batch_id: int | None = None, department_id: int | None = None,
        section_id: int | None = None, course_id: int | None = None,
        due_at=None, files=None,
    ) -> Announcement:
        ann = Announcement(
            title=title, body=body, created_by_id=created_by_id,
            audience_role=audience_role, type=ann_type,
            batch_id=batch_id, department_id=department_id,
            section_id=section_id, course_id=course_id,
            due_at=due_at,
        )
        db.session.add(ann)
        db.session.flush()

        if files:
            for f in files:
                result = save_uploaded_file(f, subfolder="announcements")
                if result:
                    db.session.add(AnnouncementAttachment(
                        announcement_id=ann.id,
                        filename=result["filename"],
                        url=result["url"],
                        mime_type=result["mime_type"],
                    ))

        db.session.commit()
        return ann

    @staticmethod
    def get_for_student(batch_id=None, department_id=None, section_id=None):
        from app.repositories.announcement_repository import AnnouncementRepository
        return AnnouncementRepository.get_for_student(batch_id, department_id, section_id)

    @staticmethod
    def get_for_teacher():
        from app.repositories.announcement_repository import AnnouncementRepository
        return AnnouncementRepository.get_for_teacher()

    @staticmethod
    def get_all():
        return Announcement.query.order_by(Announcement.created_at.desc()).all()

    @staticmethod
    def add_comment(announcement_id: int, author_id: int, body: str) -> AnnouncementComment:
        comment = AnnouncementComment(
            announcement_id=announcement_id,
            author_id=author_id,
            body=body,
        )
        db.session.add(comment)
        db.session.commit()
        return comment

    @staticmethod
    def submit_assignment(announcement_id: int, student_id: int, file) -> AnnouncementSubmission | None:
        result = save_uploaded_file(file, subfolder="submissions")
        if not result:
            return None
        submission = AnnouncementSubmission(
            announcement_id=announcement_id,
            student_id=student_id,
            filename=result["filename"],
            url=result["url"],
            mime_type=result["mime_type"],
        )
        db.session.add(submission)
        db.session.commit()
        return submission

    @staticmethod
    def get_submissions(announcement_id: int):
        return AnnouncementSubmission.query.filter_by(
            announcement_id=announcement_id
        ).all()
