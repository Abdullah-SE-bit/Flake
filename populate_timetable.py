
"""Populate timetable_slots with sample data (ORM version)."""

from __future__ import annotations

import random

from app import create_app
from app.extensions import db
from app.models import TimetableSlot, TeacherCourse, Section


def populate_timetable() -> None:
    app = create_app("development")
    with app.app_context():
        # Ensure sections exist
        sections = Section.query.all()
        if not sections:
            for name in ("A", "B", "C"):
                db.session.add(Section(name=name))
            db.session.commit()
            sections = Section.query.all()

        # Clear existing data
        TimetableSlot.query.delete()
        db.session.commit()

        teacher_courses = TeacherCourse.query.all()
        if not teacher_courses:
            print("No teacher-course mappings found. Seed data first.")
            return

        time_slots = [
            ("09:00", "10:30"),
            ("11:00", "12:30"),
            ("14:00", "15:30"),
            ("16:00", "17:30"),
        ]

        lecture_rooms = [
            "Room 201", "Room 202", "Room 203", "Room 204", "Room 205",
            "Room 301", "Room 302", "Room 303", "Room 304", "Room 305",
            "Room 401", "Room 402", "Room 403", "Room 501", "Room 502",
        ]

        lab_rooms = [
            "Lab 1", "Lab 2", "Lab 3", "Lab 4",
            "Lab 5", "Lab 6", "Lab 7", "Lab 8",
        ]

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

        used_slots: set[tuple[int, str, str]] = set()
        total_created = 0

        for link in teacher_courses:
            if not link.teacher or not link.course:
                continue

            is_lab = link.course.course_code.startswith("CL-")
            num_classes = random.randint(2, 3)

            for _ in range(num_classes):
                for _attempt in range(50):
                    day = random.choice(days)
                    start_time, end_time = random.choice(time_slots)
                    section = random.choice(sections)

                    if is_lab:
                        room = random.choice(lab_rooms)
                        class_type = "Lab"
                    else:
                        room = random.choice(lecture_rooms)
                        class_type = random.choice(["Lecture", "Lecture", "Tutorial"])

                    slot_key = (link.teacher_id, day, start_time)
                    if slot_key in used_slots:
                        continue

                    used_slots.add(slot_key)
                    db.session.add(TimetableSlot(
                        teacher_id=link.teacher_id,
                        course_id=link.course_id,
                        day=day,
                        start_time=start_time,
                        end_time=end_time,
                        room=room,
                        section_id=section.id,
                        class_type=class_type,
                    ))
                    total_created += 1
                    break

        db.session.commit()

        teacher_ids = {link.teacher_id for link in teacher_courses}
        avg = (total_created / len(teacher_ids)) if teacher_ids else 0

        print("\n" + "=" * 60)
        print("Timetable populated successfully")
        print("=" * 60)
        print("Stats:")
        print(f"  - Total teachers: {len(teacher_ids)}")
        print(f"  - Total classes scheduled: {total_created}")
        print(f"  - Average classes per teacher: {avg:.1f}")
        print("=" * 60 + "\n")

        print("Sample schedule (first 5 entries):")
        sample = TimetableSlot.query.limit(5).all()
        for slot in sample:
            teacher_name = slot.teacher.name if slot.teacher else ""
            course_code = slot.course.course_code if slot.course else ""
            print(
                f"  {teacher_name[:20]:20} | {course_code:10} | {slot.day:10} "
                f"| {slot.start_time}-{slot.end_time} | {slot.room:10} "
                f"| {slot.section.name if slot.section else '':10} | {slot.class_type}"
            )
        print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    populate_timetable()