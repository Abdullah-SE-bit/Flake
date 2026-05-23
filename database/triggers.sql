-- =============================================================================
-- FLAKE Student Portal – Trigger Definitions
-- Run AFTER table creation.  All statements use CREATE TRIGGER IF NOT EXISTS.
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- 1. Auto-set updated_at on every UPDATE to the users table
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
AFTER UPDATE ON users
FOR EACH ROW
BEGIN
    UPDATE users
       SET updated_at = datetime('now')
     WHERE id = NEW.id;
END;


-- ─────────────────────────────────────────────────────────────────────────────
-- 2. Prevent a student from enrolling twice in the same course (active)
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_prevent_duplicate_enrollment
BEFORE INSERT ON enrollments
FOR EACH ROW
WHEN EXISTS (
    SELECT 1
      FROM enrollments
     WHERE student_id = NEW.student_id
       AND course_id  = NEW.course_id
       AND status     = 'active'
)
BEGIN
    SELECT RAISE(ABORT,
        'Duplicate enrollment: student already has an active enrollment for this course.');
END;


-- ─────────────────────────────────────────────────────────────────────────────
-- 3. Prevent duplicate feedback for the same student + course
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_prevent_duplicate_feedback
BEFORE INSERT ON feedback
FOR EACH ROW
WHEN EXISTS (
    SELECT 1
      FROM feedback
     WHERE student_id = NEW.student_id
       AND course_id  = NEW.course_id
)
BEGIN
    SELECT RAISE(ABORT,
        'Duplicate feedback: student has already submitted feedback for this course.');
END;


-- ─────────────────────────────────────────────────────────────────────────────
-- 4. Auto-complete the matching enrollment when a passed_course is recorded
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_auto_complete_enrollment
AFTER INSERT ON passed_courses
FOR EACH ROW
BEGIN
    UPDATE enrollments
       SET status = 'completed'
     WHERE student_id = NEW.student_id
       AND course_id  = NEW.course_id
       AND status     = 'active';
END;


-- ─────────────────────────────────────────────────────────────────────────────
-- 5. Prevent a teacher from having two classes at the same day + start_time
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_prevent_timetable_conflict
BEFORE INSERT ON timetable_slots
FOR EACH ROW
WHEN EXISTS (
    SELECT 1
      FROM timetable_slots
     WHERE teacher_id  = NEW.teacher_id
       AND day         = NEW.day
       AND start_time  = NEW.start_time
)
BEGIN
    SELECT RAISE(ABORT,
        'Timetable conflict: teacher already has a class at this day and time.');
END;


-- ─────────────────────────────────────────────────────────────────────────────
-- 6. Validate marks on INSERT — obtained must not exceed total_marks
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_validate_marks_insert
BEFORE INSERT ON student_marks
FOR EACH ROW
WHEN NEW.obtained > (
    SELECT total_marks
      FROM mark_items
     WHERE id = NEW.mark_item_id
)
BEGIN
    SELECT RAISE(ABORT,
        'Invalid marks: obtained marks exceed total marks for this item.');
END;


-- ─────────────────────────────────────────────────────────────────────────────
-- 7. Validate marks on UPDATE — same rule as above
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TRIGGER IF NOT EXISTS trg_validate_marks_update
BEFORE UPDATE OF obtained ON student_marks
FOR EACH ROW
WHEN NEW.obtained > (
    SELECT total_marks
      FROM mark_items
     WHERE id = NEW.mark_item_id
)
BEGIN
    SELECT RAISE(ABORT,
        'Invalid marks: obtained marks exceed total marks for this item.');
END;
