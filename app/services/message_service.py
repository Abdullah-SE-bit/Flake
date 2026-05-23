"""
Message service — chat history, contacts, real-time messaging.
"""

from __future__ import annotations

from app.extensions import db
from app.models import Message, User, Student, Teacher, Enrollment, TeacherCourse


class MessageService:
    """Business logic for the messaging system."""

    @staticmethod
    def send_message(sender_id: int, receiver_id: int, body: str) -> Message:
        msg = Message(sender_id=sender_id, receiver_id=receiver_id, body=body)
        db.session.add(msg)
        db.session.commit()
        return msg

    @staticmethod
    def get_conversation(user_a_id: int, user_b_id: int) -> list[dict]:
        from app.repositories.message_repository import MessageRepository
        messages = MessageRepository.get_conversation(user_a_id, user_b_id)
        return [
            {
                "id": m.id,
                "sender_id": m.sender_id,
                "receiver_id": m.receiver_id,
                "body": m.body,
                "message": m.body,
                "timestamp": m.timestamp.isoformat() if m.timestamp else None,
                "is_read": m.is_read,
            }
            for m in messages
        ]

    @staticmethod
    def mark_as_read(sender_id: int, receiver_id: int) -> None:
        Message.query.filter_by(
            sender_id=sender_id, receiver_id=receiver_id, is_read=False
        ).update({"is_read": True})
        db.session.commit()

    @staticmethod
    def get_student_contacts(student_id: int) -> list[dict]:
        """Get teachers of courses the student is enrolled in."""
        student = db.session.get(Student, student_id)
        if not student:
            return []
        enrollments = Enrollment.query.filter_by(
            student_id=student_id, status="active"
        ).all()
        teacher_ids = set()
        contacts = []
        for e in enrollments:
            tcs = TeacherCourse.query.filter_by(course_id=e.course_id).all()
            for tc in tcs:
                if tc.teacher_id not in teacher_ids:
                    teacher_ids.add(tc.teacher_id)
                    teacher = tc.teacher
                    if teacher:
                        contacts.append({
                            "user_id": teacher.user_id,
                            "name": teacher.name,
                            "identifier": teacher.teacher_code,
                            "role": "teacher",
                        })
        return contacts

    @staticmethod
    def get_teacher_contacts(teacher_id: int) -> list[dict]:
        """Get students enrolled in the teacher's courses."""
        tcs = TeacherCourse.query.filter_by(teacher_id=teacher_id).all()
        student_ids = set()
        contacts = []
        for tc in tcs:
            enrollments = Enrollment.query.filter_by(
                course_id=tc.course_id, status="active"
            ).all()
            for e in enrollments:
                if e.student_id not in student_ids:
                    student_ids.add(e.student_id)
                    student = e.student
                    if student:
                        contacts.append({
                            "user_id": student.user_id,
                            "name": student.name,
                            "identifier": student.roll_no,
                            "role": "student",
                        })
        return contacts

    @staticmethod
    def get_admin_contacts() -> list[dict]:
        """Admin can message anyone."""
        users = User.query.filter(User.role != "admin", User.is_active == True).all()
        contacts = []
        for u in users:
            name = u.username
            identifier = u.username
            if u.student:
                name = u.student.name
                identifier = u.student.roll_no
            elif u.teacher:
                name = u.teacher.name
                identifier = u.teacher.teacher_code
            contacts.append({
                "user_id": u.id,
                "name": name,
                "identifier": identifier,
                "role": u.role,
            })
        return contacts
