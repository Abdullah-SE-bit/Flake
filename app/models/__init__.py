"""
Models package — all ORM models re-exported for convenient access.

Usage::

    from app.models import User, Student, Course, Enrollment
"""

from app.models.user import User
from app.models.department import Department
from app.models.batch import Batch
from app.models.section import Section
from app.models.semester import Semester
from app.models.student import Student
from app.models.teacher import Teacher
from app.models.admin import Admin
from app.models.course import Course
from app.models.teacher_course import TeacherCourse
from app.models.enrollment import Enrollment
from app.models.passed_course import PassedCourse
from app.models.attendance import AttendanceSession, AttendanceRecord
from app.models.marks import MarkItem, StudentMark
from app.models.feedback import Feedback
from app.models.message import Message
from app.models.announcement import (
    Announcement,
    AnnouncementAttachment,
    AnnouncementComment,
    AnnouncementSubmission,
)
from app.models.timetable import TimetableSlot

__all__ = [
    "User",
    "Department",
    "Batch",
    "Section",
    "Semester",
    "Student",
    "Teacher",
    "Admin",
    "Course",
    "TeacherCourse",
    "Enrollment",
    "PassedCourse",
    "AttendanceSession",
    "AttendanceRecord",
    "MarkItem",
    "StudentMark",
    "Feedback",
    "Message",
    "Announcement",
    "AnnouncementAttachment",
    "AnnouncementComment",
    "AnnouncementSubmission",
    "TimetableSlot",
]
