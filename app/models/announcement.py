"""Announcement models — posts, attachments, comments, and submissions."""

from sqlalchemy.sql import func

from app.extensions import db


class Announcement(db.Model):
    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    audience_role = db.Column(
        db.String(10), nullable=False
    )  # student | teacher | all
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id"), nullable=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=True
    )
    section_id = db.Column(
        db.Integer, db.ForeignKey("sections.id"), nullable=True
    )
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id"), nullable=True
    )
    type = db.Column(
        db.String(20), nullable=False, default="text"
    )  # text | assignment
    due_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, server_default=func.now())

    # ── relationships ─────────────────────────────────────────────────
    created_by = db.relationship("User", backref="announcements", lazy="joined")
    batch = db.relationship("Batch", backref="announcements", lazy="joined")
    department = db.relationship(
        "Department", backref="announcements", lazy="joined"
    )
    section = db.relationship("Section", backref="announcements", lazy="joined")
    course = db.relationship("Course", backref="announcements", lazy="joined")
    attachments = db.relationship(
        "AnnouncementAttachment",
        back_populates="announcement",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    comments = db.relationship(
        "AnnouncementComment",
        back_populates="announcement",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    submissions = db.relationship(
        "AnnouncementSubmission",
        back_populates="announcement",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<Announcement {self.id} {self.title!r}>"


# ======================================================================
# Attachment
# ======================================================================
class AnnouncementAttachment(db.Model):
    __tablename__ = "announcement_attachments"

    id = db.Column(db.Integer, primary_key=True)
    announcement_id = db.Column(
        db.Integer, db.ForeignKey("announcements.id"), nullable=False
    )
    filename = db.Column(db.String(255), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    mime_type = db.Column(db.String(100))

    # ── relationships ─────────────────────────────────────────────────
    announcement = db.relationship("Announcement", back_populates="attachments")

    def __repr__(self) -> str:
        return f"<AnnouncementAttachment {self.filename!r}>"


# ======================================================================
# Comment
# ======================================================================
class AnnouncementComment(db.Model):
    __tablename__ = "announcement_comments"

    id = db.Column(db.Integer, primary_key=True)
    announcement_id = db.Column(
        db.Integer, db.ForeignKey("announcements.id"), nullable=False
    )
    author_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.now())

    # ── relationships ─────────────────────────────────────────────────
    announcement = db.relationship("Announcement", back_populates="comments")
    author = db.relationship("User", backref="announcement_comments", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<AnnouncementComment {self.id} "
            f"announcement_id={self.announcement_id}>"
        )


# ======================================================================
# Submission (for assignment-type announcements)
# ======================================================================
class AnnouncementSubmission(db.Model):
    __tablename__ = "announcement_submissions"

    id = db.Column(db.Integer, primary_key=True)
    announcement_id = db.Column(
        db.Integer, db.ForeignKey("announcements.id"), nullable=False
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id"), nullable=False
    )
    filename = db.Column(db.String(255), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    mime_type = db.Column(db.String(100))
    submitted_at = db.Column(db.DateTime, server_default=func.now())

    # ── relationships ─────────────────────────────────────────────────
    announcement = db.relationship("Announcement", back_populates="submissions")
    student = db.relationship(
        "Student", backref="announcement_submissions", lazy="joined"
    )

    def __repr__(self) -> str:
        return (
            f"<AnnouncementSubmission {self.id} "
            f"student_id={self.student_id}>"
        )
