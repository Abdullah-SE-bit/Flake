-- =============================================================================
-- FLAKE Student Portal – View Definitions
-- Run AFTER table creation.  All statements use CREATE VIEW IF NOT EXISTS.
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- v_student_transcript
-- Joins passed_courses → students → courses.
-- Maps letter grades to a 4.0-scale grade point value.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS v_student_transcript AS
SELECT
    pc.student_id,
    s.roll_no,
    s.name               AS student_name,
    c.course_code,
    c.course_name,
    c.credit_hours,
    c.semester,
    pc.grade,
    CASE pc.grade
        WHEN 'A+' THEN 4.00
        WHEN 'A'  THEN 4.00
        WHEN 'A-' THEN 3.67
        WHEN 'B+' THEN 3.33
        WHEN 'B'  THEN 3.00
        WHEN 'B-' THEN 2.67
        WHEN 'C+' THEN 2.33
        WHEN 'C'  THEN 2.00
        WHEN 'C-' THEN 1.67
        WHEN 'D'  THEN 1.00
        WHEN 'F'  THEN 0.00
        ELSE NULL
    END AS grade_points
FROM passed_courses  pc
JOIN students        s  ON s.id = pc.student_id
JOIN users           u  ON u.id = s.user_id
JOIN courses         c  ON c.id = pc.course_id;


-- ─────────────────────────────────────────────────────────────────────────────
-- v_attendance_summary
-- Aggregated attendance per student per course.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS v_attendance_summary AS
SELECT
    ar.student_id,
    asess.course_id,
    c.course_code,
    c.course_name,
    COUNT(*)                                                      AS total_classes,
    SUM(CASE WHEN ar.status = 'P' THEN 1 ELSE 0 END)             AS present_count,
    SUM(CASE WHEN ar.status = 'A' THEN 1 ELSE 0 END)             AS absent_count,
    SUM(CASE WHEN ar.status = 'L' THEN 1 ELSE 0 END)             AS leave_count,
    ROUND(
        100.0 * SUM(CASE WHEN ar.status = 'P' THEN 1 ELSE 0 END)
        / COUNT(*),
        1
    ) AS attendance_pct
FROM attendance_records  ar
JOIN attendance_sessions asess ON asess.id = ar.session_id
JOIN courses             c     ON c.id     = asess.course_id
GROUP BY ar.student_id, asess.course_id;


-- ─────────────────────────────────────────────────────────────────────────────
-- v_teacher_feedback_summary
-- Average feedback ratings per teacher per course.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS v_teacher_feedback_summary AS
SELECT
    t.id                                  AS teacher_id,
    t.teacher_code,
    t.name                                AS teacher_name,
    c.course_code,
    c.course_name,
    COUNT(*)                              AS feedback_count,
    ROUND(AVG(f.teaching_quality), 2)     AS avg_teaching_quality,
    ROUND(AVG(f.course_content),   2)     AS avg_course_content,
    ROUND(AVG(f.teacher_rating),   2)     AS avg_teacher_rating,
    ROUND(AVG(f.difficulty_level), 2)     AS avg_difficulty
FROM feedback   f
JOIN teachers   t  ON t.id = f.teacher_id
JOIN users      u  ON u.id = t.user_id
JOIN courses    c  ON c.id = f.course_id
GROUP BY t.id, f.course_id;


-- ─────────────────────────────────────────────────────────────────────────────
-- v_course_enrollment_counts
-- Number of active enrollments per course.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS v_course_enrollment_counts AS
SELECT
    c.id             AS course_id,
    c.course_code,
    c.course_name,
    COUNT(e.id)      AS enrolled_count
FROM courses      c
LEFT JOIN enrollments e ON e.course_id = c.id AND e.status = 'active'
GROUP BY c.id;


-- ─────────────────────────────────────────────────────────────────────────────
-- v_student_cgpa
-- Cumulative GPA across all passed courses.
-- weighted_sum = Σ(credit_hours × grade_points)
-- cgpa         = weighted_sum / total_credits
-- ─────────────────────────────────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS v_student_cgpa AS
SELECT
    pc.student_id,
    s.roll_no,
    s.name                                                   AS student_name,
    SUM(c.credit_hours)                                      AS total_credits,
    SUM(
        c.credit_hours *
        CASE pc.grade
            WHEN 'A+' THEN 4.00
            WHEN 'A'  THEN 4.00
            WHEN 'A-' THEN 3.67
            WHEN 'B+' THEN 3.33
            WHEN 'B'  THEN 3.00
            WHEN 'B-' THEN 2.67
            WHEN 'C+' THEN 2.33
            WHEN 'C'  THEN 2.00
            WHEN 'C-' THEN 1.67
            WHEN 'D'  THEN 1.00
            WHEN 'F'  THEN 0.00
            ELSE 0
        END
    )                                                        AS weighted_sum,
    ROUND(
        SUM(
            c.credit_hours *
            CASE pc.grade
                WHEN 'A+' THEN 4.00
                WHEN 'A'  THEN 4.00
                WHEN 'A-' THEN 3.67
                WHEN 'B+' THEN 3.33
                WHEN 'B'  THEN 3.00
                WHEN 'B-' THEN 2.67
                WHEN 'C+' THEN 2.33
                WHEN 'C'  THEN 2.00
                WHEN 'C-' THEN 1.67
                WHEN 'D'  THEN 1.00
                WHEN 'F'  THEN 0.00
                ELSE 0
            END
        ) * 1.0 / SUM(c.credit_hours),
        2
    )                                                        AS cgpa
FROM passed_courses  pc
JOIN students        s  ON s.id = pc.student_id
JOIN users           u  ON u.id = s.user_id
JOIN courses         c  ON c.id = pc.course_id
WHERE pc.grade IS NOT NULL
GROUP BY pc.student_id;
