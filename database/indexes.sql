-- =============================================================================
-- FLAKE Student Portal – Index Definitions
-- Run AFTER table creation.  All statements are idempotent.
-- =============================================================================

-- ─────────────────────────── users ───────────────────────────
CREATE INDEX IF NOT EXISTS uq_users_username
    ON users(username);
-- NOTE: If the ORM already creates a UNIQUE constraint on users.username,
-- this index is a no-op duplicate that SQLite silently ignores.

-- ─────────────────────────── students ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_students_roll_no
    ON students(roll_no);

CREATE INDEX IF NOT EXISTS idx_students_batch_id
    ON students(batch_id);

CREATE INDEX IF NOT EXISTS idx_students_department_id
    ON students(department_id);

CREATE INDEX IF NOT EXISTS idx_students_section_id
    ON students(section_id);

-- ─────────────────────────── teachers ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_teachers_teacher_code
    ON teachers(teacher_code);

CREATE INDEX IF NOT EXISTS idx_teachers_department_id
    ON teachers(department_id);

-- ─────────────────────────── courses ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_courses_course_code
    ON courses(course_code);

CREATE INDEX IF NOT EXISTS idx_courses_semester
    ON courses(semester);

CREATE INDEX IF NOT EXISTS idx_courses_department_id
    ON courses(department_id);

-- ─────────────────────────── teacher_courses ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_teacher_courses_teacher_course
    ON teacher_courses(teacher_id, course_id);

-- ─────────────────────────── enrollments ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_enrollments_student_course
    ON enrollments(student_id, course_id);

-- ─────────────────────────── passed_courses ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_passed_courses_student_course
    ON passed_courses(student_id, course_id);

-- ─────────────────────────── attendance_sessions ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_attendance_sessions_course_date_class
    ON attendance_sessions(course_id, session_date, class_no);

-- ─────────────────────────── attendance_records ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_attendance_records_session_student
    ON attendance_records(session_id, student_id);

-- ─────────────────────────── student_marks ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_student_marks_item_student
    ON student_marks(mark_item_id, student_id);

-- ─────────────────────────── feedback ───────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_feedback_student_course
    ON feedback(student_id, course_id);

-- ─────────────────────────── messages ───────────────────────────
CREATE INDEX IF NOT EXISTS idx_messages_sender_ts
    ON messages(sender_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_messages_receiver_ts
    ON messages(receiver_id, timestamp);

-- Composite index for fast conversation-thread lookup
CREATE INDEX IF NOT EXISTS idx_messages_conversation
    ON messages(sender_id, receiver_id, timestamp);

-- ─────────────────────────── timetable_slots ───────────────────────────
CREATE INDEX IF NOT EXISTS idx_timetable_teacher
    ON timetable_slots(teacher_id);

CREATE INDEX IF NOT EXISTS idx_timetable_course_section
    ON timetable_slots(course_id, section_id);

-- Prevent double-booking a teacher at the same day + start_time
CREATE UNIQUE INDEX IF NOT EXISTS uq_timetable_teacher_day_time
    ON timetable_slots(teacher_id, day, start_time);

-- ─────────────────────────── announcements ───────────────────────────
CREATE INDEX IF NOT EXISTS idx_announcements_audience_role
    ON announcements(audience_role);

CREATE INDEX IF NOT EXISTS idx_announcements_created_at
    ON announcements(created_at);
