# 🏗️ FLAKE Portal — Full Architectural Refactoring Plan

## Problem Statement

The current codebase is a **3,257-line procedural monolith** in a single [app.py](file:///c:/Users/chabd/Student-Portal-Project/app.py):
- All routes, business logic, and data access in one file
- No password hashing; passwords stored as plaintext
- Wide, denormalized tables with no indexes, triggers, or views
- No CSRF protection or proper auth middleware
- Duplicate imports, duplicate function definitions
- Hardcoded secret keys and credentials
- Data seeded from Excel with no migration system

## Goal

Transform into a **production-grade, modular Flask application** with:
- OOP layered architecture (Routes → Services → Repositories → ORM)
- 3NF+ normalized database with triggers, views, indexes, and transactions
- Proper security (hashing, CSRF, Flask-Login, role-based guards)
- Blueprint-based routing
- SQLAlchemy ORM with Alembic migrations

---

## User Review Required

> [!IMPORTANT]
> **Database Engine**: This plan uses **SQLite** for development but the architecture supports swapping to **PostgreSQL** later. Do you want to start with PostgreSQL now, or keep SQLite and migrate later?

> [!IMPORTANT]
> **Frontend**: This plan keeps Jinja2 templates and only refactors the backend. The templates will need minor updates (url_for names change due to Blueprints). Is that acceptable, or do you also want a frontend framework (React, Vue)?

> [!WARNING]
> **Breaking Change**: The refactored database schema is fundamentally different. The Excel seeding pipeline ([create_db.py](file:///c:/Users/chabd/Student-Portal-Project/create_db.py)) will be rewritten to map old data into the new normalized schema. Existing `flake.db` and `announcements.db` data will NOT be compatible.

---

## Open Questions

> [!IMPORTANT]
> 1. **Single DB vs Dual DB**: Currently announcements live in a separate `announcements.db`. Should we merge everything into one database for simpler transactions and FK integrity?
> 2. **Teacher Password Policy**: Currently teacher passwords are auto-derived from their ID (last 4 digits). Should we switch to real editable passwords like students/admins?
> 3. **Role Expansion**: Should we add a `superadmin` or keep just `student`, `teacher`, `admin`?
> 4. **Semester Management**: Currently semesters are hardcoded (`'22': 7, '23': 5`). Should we add a `semesters` table with start/end dates so this doesn't need code changes every year?

---

## Proposed Architecture

### Layered Architecture Overview

```mermaid
graph TB
    subgraph "Presentation Layer"
        BP["Flask Blueprints<br/>(auth, student, teacher, admin, messaging, announcements)"]
        TPL["Jinja2 Templates<br/>(unchanged, minor url_for updates)"]
    end

    subgraph "Business Logic Layer"
        SVC["Service Classes<br/>(AuthService, StudentService, TeacherService, etc.)"]
    end

    subgraph "Data Access Layer"
        REPO["Repository Classes<br/>(StudentRepository, CourseRepository, etc.)"]
        ORM["SQLAlchemy ORM Models"]
    end

    subgraph "Infrastructure"
        DB["SQLite / PostgreSQL"]
        MIG["Alembic Migrations"]
        TRIG["Triggers + Views + Indexes"]
    end

    BP --> SVC
    TPL --> BP
    SVC --> REPO
    REPO --> ORM
    ORM --> DB
    MIG --> DB
    TRIG --> DB
```

### New Project Structure

```
Student-Portal-Project/
├── app/                              # Application package
│   ├── __init__.py                   # App factory (create_app)
│   ├── config.py                     # Config classes (Dev, Prod, Test)
│   ├── extensions.py                 # SQLAlchemy, SocketIO, Login, CSRF init
│   │
│   ├── models/                       # SQLAlchemy ORM Models (1 file per entity)
│   │   ├── __init__.py               # Exports all models
│   │   ├── user.py                   # User (unified auth)
│   │   ├── student.py                # Student profile
│   │   ├── teacher.py                # Teacher profile
│   │   ├── admin.py                  # Admin profile
│   │   ├── department.py             # Department lookup
│   │   ├── batch.py                  # Batch/cohort lookup
│   │   ├── section.py                # Section lookup
│   │   ├── course.py                 # Course catalog
│   │   ├── enrollment.py             # Student-Course enrollment
│   │   ├── passed_course.py          # Completed courses with grades
│   │   ├── attendance.py             # Sessions + Records
│   │   ├── marks.py                  # MarkItem + StudentMark
│   │   ├── feedback.py               # Course/teacher evaluations
│   │   ├── message.py                # Chat messages
│   │   ├── announcement.py           # Announcements + attachments
│   │   └── timetable.py              # Schedule slots
│   │
│   ├── services/                     # Business logic (OOP classes)
│   │   ├── __init__.py
│   │   ├── auth_service.py           # Login, register, password hashing
│   │   ├── student_service.py        # Student profile, transcript, fee
│   │   ├── teacher_service.py        # Teacher profile, course info
│   │   ├── course_service.py         # Registration, prerequisites
│   │   ├── attendance_service.py     # Take/view/edit attendance
│   │   ├── marks_service.py          # CRUD mark items + student scores
│   │   ├── feedback_service.py       # Submit/view feedback
│   │   ├── message_service.py        # Chat history, contacts
│   │   ├── announcement_service.py   # Create/view/comment/submit
│   │   └── timetable_service.py      # Schedule retrieval
│   │
│   ├── repositories/                 # Data access layer (thin DB wrappers)
│   │   ├── __init__.py
│   │   ├── base_repository.py        # Generic CRUD base class
│   │   ├── user_repository.py
│   │   ├── student_repository.py
│   │   ├── teacher_repository.py
│   │   ├── course_repository.py
│   │   ├── enrollment_repository.py
│   │   ├── attendance_repository.py
│   │   ├── marks_repository.py
│   │   ├── feedback_repository.py
│   │   ├── message_repository.py
│   │   ├── announcement_repository.py
│   │   └── timetable_repository.py
│   │
│   ├── routes/                       # Flask Blueprints
│   │   ├── __init__.py               # Registers all blueprints
│   │   ├── auth.py                   # /auth/login, /auth/logout, etc.
│   │   ├── student.py                # /student/* routes
│   │   ├── teacher.py                # /teacher/* routes
│   │   ├── admin.py                  # /admin/* routes
│   │   ├── messaging.py              # /messages/*, socket events
│   │   └── announcements.py          # /announcements/*
│   │
│   ├── middleware/                    # Cross-cutting concerns
│   │   ├── __init__.py
│   │   ├── auth_guard.py             # @login_required, @role_required decorators
│   │   └── error_handlers.py         # 404, 500, etc.
│   │
│   ├── utils/                        # Helpers
│   │   ├── __init__.py
│   │   ├── roll_no_parser.py         # Extract batch/dept/section from Roll_No
│   │   ├── grade_calculator.py       # GPA computation
│   │   └── file_upload.py            # Secure file upload helper
│   │
│   └── templates/                    # Moved here (Flask convention)
│       ├── base.html                 # NEW: master layout (shared header/sidebar)
│       ├── auth/                     # Login pages
│       ├── student/                  # Student pages
│       ├── teacher/                  # Teacher pages
│       └── admin/                    # Admin pages
│
├── migrations/                       # Alembic migration folder
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
│
├── database/                         # DB advanced features
│   ├── triggers.sql                  # All triggers
│   ├── views.sql                     # All views
│   ├── indexes.sql                   # All indexes
│   └── seed.py                       # Data seeder (replaces create_db.py)
│
├── static/                           # CSS/images (unchanged)
├── data/                             # Excel source data (unchanged)
├── tests/                            # Unit + integration tests
│   ├── test_auth.py
│   ├── test_student.py
│   ├── test_teacher.py
│   └── test_models.py
│
├── .env                              # Environment variables (SECRET_KEY, DB_URI)
├── .env.example                      # Template for .env
├── requirements.txt                  # Updated dependencies
├── run.py                            # Entry point: from app import create_app
└── README.md                         # Updated documentation
```

---

## Proposed Changes

### Phase 1: Foundation — Project Scaffolding & Config

Sets up the new directory structure, app factory pattern, and dependency management.

---

#### [NEW] `requirements.txt`

```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.7         # Alembic wrapper
Flask-Login==0.6.3            # Session-based auth
Flask-WTF==1.2.1              # CSRF protection
Flask-SocketIO==5.3.4
python-socketio==5.8.0
python-dotenv==1.0.1          # .env loading
Werkzeug==3.0.2
Jinja2==3.1.3
pandas==2.2.3                 # Still needed for Excel seeding
bcrypt==4.2.0                 # Password hashing
```

#### [NEW] `.env` / `.env.example`
```
SECRET_KEY=<randomly-generated-64-char-hex>
DATABASE_URI=sqlite:///flake.db
UPLOAD_FOLDER=static/uploads
FLASK_ENV=development
```

#### [NEW] `app/__init__.py` — App Factory
```python
def create_app(config_name='development'):
    app = Flask(__name__, template_folder='templates', static_folder='../static')
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    socketio.init_app(app)

    # Register blueprints
    from app.routes import register_blueprints
    register_blueprints(app)

    # Register error handlers
    from app.middleware.error_handlers import register_error_handlers
    register_error_handlers(app)

    return app
```

#### [NEW] `app/config.py`
```python
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///flake.db'

class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI')
```

#### [NEW] `app/extensions.py`
```python
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_socketio import SocketIO

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
socketio = SocketIO(cors_allowed_origins="*")
```

#### [NEW] `run.py` — Entry Point
```python
from app import create_app, socketio
app = create_app()
if __name__ == '__main__':
    socketio.run(app, debug=True)
```

---

### Phase 2: Database Normalization — 3NF+ Schema

The current schema has these normalization violations:

| Problem | Table | Violation | Fix |
|---------|-------|-----------|-----|
| `Course_Code`, `Course_Name` embedded in `teachers` | `teachers` | 2NF — partial dependency | Remove; use `teacher_courses` junction |
| `Name` denormalized in `attendance` | `attendance` | 3NF — transitive dependency | Remove; join via `students.Roll_No` |
| Roll_No encodes batch + dept + section | `students` | 1NF — compound value | Add FK columns for `batch_id`, `department_id`, `section_id` |
| No PKs on junction tables | `enrollments`, `passed_courses` | No entity integrity | Add surrogate PKs + unique constraints |
| Plaintext passwords in data column | `students` | Security anti-pattern | Move to separate `users` table with hashed passwords |
| Two separate databases | `flake.db` + `announcements.db` | No cross-DB FK integrity | Merge into single DB |

---

#### Normalized Entity-Relationship Diagram

```mermaid
erDiagram
    users {
        int id PK
        string username UK
        string password_hash
        string role "student|teacher|admin"
        datetime created_at
        datetime updated_at
        bool is_active
    }

    departments {
        int id PK
        string code UK "SE, AI, DS, CY"
        string name "Software Engineering, etc."
    }

    batches {
        int id PK
        string code UK "22, 23, 24, 25"
        int year "2022, 2023, etc."
        int current_semester
    }

    sections {
        int id PK
        string name UK "A, B, C"
    }

    students {
        int id PK
        int user_id FK
        string roll_no UK
        string name
        string gender
        date dob
        string cnic
        string email
        string mobile_no
        string current_address
        string permanent_address
        string home_phone
        string postal_code
        int batch_id FK
        int department_id FK
        int section_id FK
    }

    teachers {
        int id PK
        int user_id FK
        string teacher_code UK
        string name
        string gender
        date dob
        string cnic
        string email
        string mobile_no
        string current_address
        string permanent_address
        string home_phone
        string postal_code
        int department_id FK
    }

    admins {
        int id PK
        int user_id FK
        string admin_code UK
    }

    courses {
        int id PK
        string course_code UK
        string course_name
        int credit_hours
        int semester
        int department_id FK
        int prerequisite_id FK "self-ref → courses.id"
    }

    teacher_courses {
        int id PK
        int teacher_id FK
        int course_id FK
    }

    enrollments {
        int id PK
        int student_id FK
        int course_id FK
        string status "active|dropped|completed"
        datetime enrolled_at
    }

    passed_courses {
        int id PK
        int student_id FK
        int course_id FK
        string grade
    }

    attendance_sessions {
        int id PK
        int course_id FK
        int teacher_id FK
        date session_date
        int class_no
    }

    attendance_records {
        int id PK
        int session_id FK
        int student_id FK
        string status "P|A|L"
    }

    mark_items {
        int id PK
        int course_id FK
        int teacher_id FK
        string category
        int item_no
        string title
        int total_marks
        datetime created_at
    }

    student_marks {
        int id PK
        int mark_item_id FK
        int student_id FK
        int obtained
    }

    feedback {
        int id PK
        int student_id FK
        int course_id FK
        int teacher_id FK
        int teaching_quality
        int course_content
        int difficulty_level
        int teacher_rating
        string classroom_environment
        string assessment_fairness
        string learning_resources
        string course_organization
        text suggestions
        datetime submitted_at
    }

    messages {
        int id PK
        int sender_id FK "→ users.id"
        int receiver_id FK "→ users.id"
        text body
        datetime timestamp
        bool is_read
    }

    announcements {
        int id PK
        string title
        text body
        int created_by FK "→ users.id"
        string audience_role
        int batch_id FK "nullable"
        int department_id FK "nullable"
        int section_id FK "nullable"
        int course_id FK "nullable"
        string type "text|assignment"
        datetime due_at "nullable"
        datetime created_at
    }

    announcement_attachments {
        int id PK
        int announcement_id FK
        string filename
        string url
        string mime_type
    }

    announcement_comments {
        int id PK
        int announcement_id FK
        int author_id FK "→ users.id"
        text body
        datetime created_at
    }

    announcement_submissions {
        int id PK
        int announcement_id FK
        int student_id FK
        string filename
        string url
        string mime_type
        datetime submitted_at
    }

    timetable_slots {
        int id PK
        int teacher_id FK
        int course_id FK
        string day
        time start_time
        time end_time
        string room
        int section_id FK
        string class_type "Lecture|Lab|Tutorial"
    }

    users ||--o| students : "has profile"
    users ||--o| teachers : "has profile"
    users ||--o| admins : "has profile"
    departments ||--o{ students : "belongs to"
    departments ||--o{ teachers : "belongs to"
    departments ||--o{ courses : "offered by"
    batches ||--o{ students : "enrolled in"
    sections ||--o{ students : "assigned to"
    courses ||--o| courses : "has prerequisite"
    teachers ||--o{ teacher_courses : "teaches"
    courses ||--o{ teacher_courses : "taught by"
    students ||--o{ enrollments : "registers"
    courses ||--o{ enrollments : "has"
    students ||--o{ passed_courses : "completed"
    courses ||--o{ passed_courses : "passed"
    attendance_sessions ||--o{ attendance_records : "contains"
    students ||--o{ attendance_records : "attended"
    mark_items ||--o{ student_marks : "graded"
    students ||--o{ student_marks : "scored"
    students ||--o{ feedback : "submits"
    users ||--o{ messages : "sends"
    users ||--o{ messages : "receives"
    users ||--o{ announcements : "creates"
    announcements ||--o{ announcement_attachments : "has"
    announcements ||--o{ announcement_comments : "discussed"
    announcements ||--o{ announcement_submissions : "submitted"
    sections ||--o{ timetable_slots : "scheduled"
```

#### Key Normalization Changes Summary

| Old | New | Why |
|-----|-----|-----|
| `students.Password` (plaintext, derived from Roll_No) | `users.password_hash` (bcrypt) | Unified auth, proper hashing |
| Roll_No encodes batch+dept+section | Separate `batch_id`, `department_id`, `section_id` FKs | 1NF — atomic values |
| `teachers.Course_Code`, `teachers.Course_Name` | Removed; `teacher_courses` junction only | 2NF — no partial dependencies |
| `attendance.Name` | Removed; join via `student_id` FK | 3NF — no transitive dependencies |
| `enrollments` (no PK, no status) | `id` PK + `status` column + `enrolled_at` | Entity integrity + lifecycle tracking |
| `passed_courses` (no PK) | `id` PK + unique constraint | Entity integrity |
| Separate `announcements.db` | Merged into main DB | Single source of truth, cross-table FKs |
| `messages.sender_type` + `sender_id` (polymorphic) | `sender_id` → `users.id` FK | Proper referential integrity |

---

### Phase 3: Advanced Database Features

#### [NEW] `database/indexes.sql`

```sql
-- Auth (login lookups)
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- Student lookups
CREATE UNIQUE INDEX IF NOT EXISTS idx_students_roll_no ON students(roll_no);
CREATE INDEX IF NOT EXISTS idx_students_batch ON students(batch_id);
CREATE INDEX IF NOT EXISTS idx_students_department ON students(department_id);
CREATE INDEX IF NOT EXISTS idx_students_section ON students(section_id);

-- Teacher lookups
CREATE UNIQUE INDEX IF NOT EXISTS idx_teachers_code ON teachers(teacher_code);
CREATE INDEX IF NOT EXISTS idx_teachers_department ON teachers(department_id);

-- Course lookups
CREATE UNIQUE INDEX IF NOT EXISTS idx_courses_code ON courses(course_code);
CREATE INDEX IF NOT EXISTS idx_courses_semester ON courses(semester);
CREATE INDEX IF NOT EXISTS idx_courses_department ON courses(department_id);

-- Junction tables (composite unique)
CREATE UNIQUE INDEX IF NOT EXISTS idx_tc_unique ON teacher_courses(teacher_id, course_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_enroll_unique ON enrollments(student_id, course_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_passed_unique ON passed_courses(student_id, course_id);

-- Attendance (session + student lookup)
CREATE UNIQUE INDEX IF NOT EXISTS idx_att_session ON attendance_sessions(course_id, session_date, class_no);
CREATE UNIQUE INDEX IF NOT EXISTS idx_att_record ON attendance_records(session_id, student_id);

-- Marks
CREATE UNIQUE INDEX IF NOT EXISTS idx_student_mark ON student_marks(mark_item_id, student_id);

-- Feedback (one per student per course)
CREATE UNIQUE INDEX IF NOT EXISTS idx_feedback_unique ON feedback(student_id, course_id);

-- Messages (conversation lookups)
CREATE INDEX IF NOT EXISTS idx_msg_sender ON messages(sender_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_msg_receiver ON messages(receiver_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_msg_conversation ON messages(sender_id, receiver_id, timestamp);

-- Timetable (schedule lookups)
CREATE INDEX IF NOT EXISTS idx_tt_teacher ON timetable_slots(teacher_id);
CREATE INDEX IF NOT EXISTS idx_tt_course_section ON timetable_slots(course_id, section_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_tt_no_conflict
    ON timetable_slots(teacher_id, day, start_time);  -- No double-booking
```

#### [NEW] `database/views.sql`

```sql
-- Student transcript view: pre-joins courses + grades + GPA calc
CREATE VIEW IF NOT EXISTS v_student_transcript AS
SELECT
    s.id AS student_id,
    s.roll_no,
    s.name AS student_name,
    c.course_code,
    c.course_name,
    c.credit_hours,
    c.semester,
    pc.grade,
    CASE pc.grade
        WHEN 'A+' THEN 4.00 WHEN 'A' THEN 4.00 WHEN 'A-' THEN 3.67
        WHEN 'B+' THEN 3.33 WHEN 'B' THEN 3.00 WHEN 'B-' THEN 2.67
        WHEN 'C+' THEN 2.33 WHEN 'C' THEN 2.00 WHEN 'C-' THEN 1.67
        WHEN 'D'  THEN 1.00 WHEN 'F' THEN 0.00
        ELSE 0.00
    END AS grade_points
FROM passed_courses pc
JOIN students s ON pc.student_id = s.id
JOIN courses c ON pc.course_id = c.id;

-- Attendance summary per student per course
CREATE VIEW IF NOT EXISTS v_attendance_summary AS
SELECT
    ar.student_id,
    ats.course_id,
    c.course_code,
    c.course_name,
    COUNT(*) AS total_classes,
    SUM(CASE WHEN ar.status = 'P' THEN 1 ELSE 0 END) AS present_count,
    SUM(CASE WHEN ar.status = 'A' THEN 1 ELSE 0 END) AS absent_count,
    SUM(CASE WHEN ar.status = 'L' THEN 1 ELSE 0 END) AS leave_count,
    ROUND(100.0 * SUM(CASE WHEN ar.status = 'P' THEN 1 ELSE 0 END) / COUNT(*), 1) AS attendance_pct
FROM attendance_records ar
JOIN attendance_sessions ats ON ar.session_id = ats.id
JOIN courses c ON ats.course_id = c.id
GROUP BY ar.student_id, ats.course_id;

-- Teacher feedback summary (aggregated ratings per teacher)
CREATE VIEW IF NOT EXISTS v_teacher_feedback_summary AS
SELECT
    t.id AS teacher_id,
    t.teacher_code,
    t.name AS teacher_name,
    c.course_code,
    c.course_name,
    COUNT(f.id) AS feedback_count,
    ROUND(AVG(f.teaching_quality), 2) AS avg_teaching_quality,
    ROUND(AVG(f.course_content), 2) AS avg_course_content,
    ROUND(AVG(f.teacher_rating), 2) AS avg_teacher_rating,
    ROUND(AVG(f.difficulty_level), 2) AS avg_difficulty
FROM feedback f
JOIN teachers t ON f.teacher_id = t.id
JOIN courses c ON f.course_id = c.id
GROUP BY t.id, c.id;

-- Course enrollment count
CREATE VIEW IF NOT EXISTS v_course_enrollment_counts AS
SELECT
    c.id AS course_id,
    c.course_code,
    c.course_name,
    COUNT(e.id) AS enrolled_count
FROM courses c
LEFT JOIN enrollments e ON c.id = e.course_id AND e.status = 'active'
GROUP BY c.id;
```

#### [NEW] `database/triggers.sql`

```sql
-- Auto-set updated_at on users table
CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
AFTER UPDATE ON users
BEGIN
    UPDATE users SET updated_at = datetime('now') WHERE id = NEW.id;
END;

-- Prevent duplicate enrollment (belt + suspenders with unique index)
CREATE TRIGGER IF NOT EXISTS trg_prevent_duplicate_enrollment
BEFORE INSERT ON enrollments
WHEN EXISTS (
    SELECT 1 FROM enrollments
    WHERE student_id = NEW.student_id
      AND course_id = NEW.course_id
      AND status = 'active'
)
BEGIN
    SELECT RAISE(ABORT, 'Student is already enrolled in this course');
END;

-- Prevent duplicate feedback submission
CREATE TRIGGER IF NOT EXISTS trg_prevent_duplicate_feedback
BEFORE INSERT ON feedback
WHEN EXISTS (
    SELECT 1 FROM feedback
    WHERE student_id = NEW.student_id AND course_id = NEW.course_id
)
BEGIN
    SELECT RAISE(ABORT, 'Feedback already submitted for this course');
END;

-- Auto-move enrollment to "completed" when a passed_course is inserted
CREATE TRIGGER IF NOT EXISTS trg_auto_complete_enrollment
AFTER INSERT ON passed_courses
BEGIN
    UPDATE enrollments
    SET status = 'completed'
    WHERE student_id = NEW.student_id
      AND course_id = NEW.course_id
      AND status = 'active';
END;

-- Prevent teacher double-booking (same teacher, same day, same time)
CREATE TRIGGER IF NOT EXISTS trg_prevent_timetable_conflict
BEFORE INSERT ON timetable_slots
WHEN EXISTS (
    SELECT 1 FROM timetable_slots
    WHERE teacher_id = NEW.teacher_id
      AND day = NEW.day
      AND start_time = NEW.start_time
)
BEGIN
    SELECT RAISE(ABORT, 'Teacher already has a class at this time slot');
END;

-- Validate marks: obtained cannot exceed total
CREATE TRIGGER IF NOT EXISTS trg_validate_marks
BEFORE INSERT ON student_marks
WHEN NEW.obtained IS NOT NULL AND NEW.obtained > (
    SELECT total_marks FROM mark_items WHERE id = NEW.mark_item_id
)
BEGIN
    SELECT RAISE(ABORT, 'Obtained marks cannot exceed total marks');
END;

-- Same validation on update
CREATE TRIGGER IF NOT EXISTS trg_validate_marks_update
BEFORE UPDATE OF obtained ON student_marks
WHEN NEW.obtained IS NOT NULL AND NEW.obtained > (
    SELECT total_marks FROM mark_items WHERE id = NEW.mark_item_id
)
BEGIN
    SELECT RAISE(ABORT, 'Obtained marks cannot exceed total marks');
END;
```

#### Transactions in Services

All multi-step operations will use SQLAlchemy session transactions:

```python
# Example: Course registration (atomic operation)
class CourseService:
    @staticmethod
    def register_courses(student_id: int, course_ids: list[int]) -> None:
        try:
            # Delete existing active enrollments
            Enrollment.query.filter_by(
                student_id=student_id, status='active'
            ).delete()

            # Insert new enrollments
            for course_id in course_ids:
                enrollment = Enrollment(
                    student_id=student_id,
                    course_id=course_id,
                    status='active'
                )
                db.session.add(enrollment)

            db.session.commit()  # ACID: all-or-nothing
        except Exception:
            db.session.rollback()  # ACID: rollback on failure
            raise
```

---

### Phase 4: Security Hardening

#### [NEW] `app/models/user.py` — Unified Auth with Hashing

```python
import bcrypt
from flask_login import UserMixin
from app.extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(10), nullable=False)  # student|teacher|admin
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now())

    def set_password(self, password: str):
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
```

#### [NEW] `app/middleware/auth_guard.py` — Role-Based Decorators

```python
from functools import wraps
from flask import redirect, url_for, flash
from flask_login import current_user

def role_required(*roles):
    """Decorator: @role_required('student', 'admin')"""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please log in.", "warning")
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                flash("Access denied.", "danger")
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return wrapped
    return decorator
```

#### Security Improvements Summary

| Current | New |
|---------|-----|
| `app.secret_key = "supersecretkey"` | `SECRET_KEY` from `.env` (random 64-char hex) |
| Plaintext passwords in SQLite | bcrypt-hashed via `User.set_password()` |
| Manual `session['user']` checks | Flask-Login + `@login_required` + `@role_required` |
| No CSRF tokens | Flask-WTF `CSRFProtect` on all forms |
| SQL via f-strings | SQLAlchemy ORM (parameterized by default) |
| No input validation | WTForms for form validation |

---

### Phase 5: ORM Models

#### [NEW] `app/models/student.py` (example)

```python
class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    roll_no = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10))
    dob = db.Column(db.Date)
    cnic = db.Column(db.String(20))
    email = db.Column(db.String(100))
    mobile_no = db.Column(db.String(20))
    current_address = db.Column(db.Text)
    permanent_address = db.Column(db.Text)
    home_phone = db.Column(db.String(20))
    postal_code = db.Column(db.String(10))
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id'))

    # Relationships
    user = db.relationship('User', backref=db.backref('student', uselist=False))
    batch = db.relationship('Batch', backref='students')
    department = db.relationship('Department', backref='students')
    section = db.relationship('Section', backref='students')
    enrollments = db.relationship('Enrollment', backref='student', lazy='dynamic')
    passed_courses = db.relationship('PassedCourse', backref='student', lazy='dynamic')

    @property
    def current_semester(self):
        return self.batch.current_semester if self.batch else None

    def __repr__(self):
        return f'<Student {self.roll_no}: {self.name}>'
```

One model file per entity, all following this ORM pattern with relationships, properties, and `__repr__`.

---

### Phase 6: Service + Repository Layer

#### [NEW] `app/repositories/base_repository.py`

```python
class BaseRepository:
    """Generic CRUD operations for any model."""
    model = None

    @classmethod
    def get_by_id(cls, id):
        return cls.model.query.get(id)

    @classmethod
    def get_all(cls):
        return cls.model.query.all()

    @classmethod
    def create(cls, **kwargs):
        instance = cls.model(**kwargs)
        db.session.add(instance)
        db.session.flush()  # Get ID without committing
        return instance

    @classmethod
    def delete(cls, instance):
        db.session.delete(instance)
```

#### [NEW] `app/services/auth_service.py` (example)

```python
class AuthService:
    @staticmethod
    def authenticate(username: str, password: str) -> User | None:
        user = User.query.filter_by(username=username, is_active=True).first()
        if user and user.check_password(password):
            return user
        return None

    @staticmethod
    def change_password(user: User, old_pw: str, new_pw: str) -> bool:
        if not user.check_password(old_pw):
            return False
        user.set_password(new_pw)
        db.session.commit()
        return True
```

---

### Phase 7: Blueprint Routes

#### [NEW] `app/routes/auth.py` (example)

```python
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from app.services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if role not in ('student', 'teacher', 'admin'):
        abort(404)
    if request.method == 'POST':
        user = AuthService.authenticate(
            request.form['username'],
            request.form['password']
        )
        if user and user.role == role:
            login_user(user)
            return redirect(url_for(f'{role}.home'))
        flash("Invalid ID or Password", "danger")
    return render_template(f'auth/login_{role[0]}.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.landing'))
```

#### Blueprint Registration Map

| Blueprint | Prefix | Replaces |
|-----------|--------|----------|
| `auth_bp` | `/auth` | `teacher_login`, `student_login`, `admin_login`, `logout`, `change_password` |
| `student_bp` | `/student` | `student_home`, `student_attendance`, `student_marks`, `transcript`, `course_registration`, `student_fee`, `admit_card`, `student_timetable`, `student_study_plan` |
| `teacher_bp` | `/teacher` | `teacher_home`, `teacher_attendance`, `teacher_marks`, `teacher_timetable`, `teacher_courses_list`, `teacher_students_list` |
| `admin_bp` | `/admin` | `admin_dashboard`, `admin_teacher_courses`, `admin_student_departments`, `admin_student_courses` |
| `messaging_bp` | `/messages` | `student_inbox`, `teacher_inbox`, `inbox_A`, `messages`, Socket.IO events |
| `feedback_bp` | `/feedback` | `student_feedback_form`, `teacher_feedback_view`, `admin_feedback_view` |
| `announcements_bp` | `/announcements` | All announcement routes |

---

### Phase 8: Template Updates

> [!NOTE]
> Templates stay largely the same — only `url_for()` calls need updating to use Blueprint namespaces.

#### [NEW] `app/templates/base.html` — Shared Master Layout

Extract the duplicated header/sidebar/JS from the three dashboard templates into one base:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="{{ url_for('static', filename='portal_template.css') }}">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
    <title>{% block title %}FLAKE Portal{% endblock %}</title>
    {% block extra_css %}{% endblock %}
</head>
<body>
    <header>...</header>
    <div class="side-panel" id="sidePanel">
        {% block sidebar %}{% endblock %}
    </div>
    <main>{% block content %}{% endblock %}</main>
    <script>/* shared sidebar/dropdown JS */</script>
    {% block extra_js %}{% endblock %}
</body>
</html>
```

Then each dashboard becomes:
```html
{% extends "base.html" %}
{% block sidebar %}
  <a href="{{ url_for('student.home') }}">Home</a>
  <a href="{{ url_for('student.attendance') }}">Attendance</a>
  ...
{% endblock %}
```

#### Template Directory Reorganization

```
templates/
├── base.html                    # NEW master layout
├── auth/
│   ├── login_s.html             # Was login_S.html
│   ├── login_t.html             # Was login_T.html
│   ├── login_a.html             # Was login_A.html
│   └── change_password.html     # Was change_p.html
├── student/
│   ├── home.html                # Was home_S.html
│   ├── dashboard.html           # Was student_dashboard.html
│   ├── attendance.html          # Was attendance_S.html
│   ├── marks.html               # Was student_marks.html
│   ├── transcript.html
│   ├── course_registration.html
│   ├── fee_details.html
│   ├── admit_card.html
│   ├── timetable.html
│   ├── feedback_list.html
│   ├── feedback_form.html
│   └── study_plan.html
├── teacher/
│   ├── home.html
│   ├── dashboard.html
│   ├── attendance.html
│   ├── take_attendance.html
│   ├── view_attendance.html
│   ├── edit_attendance.html
│   ├── marks.html
│   ├── add_marks.html
│   ├── create_mark_item.html
│   ├── edit_mark_item.html
│   ├── timetable.html
│   ├── course_list.html
│   ├── student_list.html
│   └── feedback_view.html
├── admin/
│   ├── dashboard.html
│   ├── student_departments.html
│   ├── student_courses.html
│   ├── teacher_courses.html
│   └── feedback_view.html
├── messaging/
│   ├── inbox_student.html
│   ├── inbox_teacher.html
│   └── inbox_admin.html
├── announcements/
│   ├── student.html
│   ├── teacher.html
│   └── admin.html
└── main.html                    # Landing page
```

---

### Data Seeder

#### [NEW] `database/seed.py` — Replaces `create_db.py`

```python
"""
Reads Excel files from data/ and populates the normalized schema.
Handles:
1. Create lookup tables (departments, batches, sections)
2. Create users with hashed passwords
3. Create student/teacher/admin profiles with FK relationships
4. Import courses, enrollments, passed_courses, attendance, marks
"""
```

This script will:
- Parse Roll_No to extract batch/dept/section → create lookup records
- Create `User` records with bcrypt-hashed passwords
- Create `Student` records linked to users, batches, departments, sections
- Map old `Course_Code` strings to `courses.id` for all junction tables

---

## Execution Order

| # | Phase | What Changes | Est. Files |
|---|-------|-------------|-----------|
| 1 | **Foundation** | Directory structure, `create_app`, config, extensions, `run.py` | ~6 new |
| 2 | **Models** | All 16 SQLAlchemy ORM model files | ~16 new |
| 3 | **Database** | Alembic migration, triggers, views, indexes SQL files | ~5 new |
| 4 | **Repositories** | Base + 11 repository classes | ~12 new |
| 5 | **Services** | 10 service classes with business logic | ~10 new |
| 6 | **Security** | Auth guard middleware, Flask-Login setup, CSRF | ~3 new |
| 7 | **Blueprints** | 7 blueprint route files + registration | ~8 new |
| 8 | **Templates** | Reorganize into subdirs, update `url_for`, create `base.html` | ~43 moved/edited |
| 9 | **Seeder** | New `database/seed.py` to replace `create_db.py` | ~1 new |
| 10 | **Testing** | Unit tests for models, services, auth | ~4 new |

**Total**: ~65 new files, 43 template updates, original `app.py` fully replaced.

---

## Verification Plan

### Automated Tests
```bash
# Run all tests
python -m pytest tests/ -v

# Test database migrations
flask db upgrade
flask db downgrade
flask db upgrade  # Ensure idempotent

# Test seeder
python database/seed.py
```

### Manual Verification
- Login as student, teacher, admin — verify all dashboards load
- Test course registration flow end-to-end
- Send real-time messages between student and teacher
- Submit feedback, verify it appears in teacher/admin views
- Create announcement with file attachment, verify student sees it
- Verify attendance and marks CRUD cycles
- Confirm triggers fire (e.g., try duplicate enrollment, marks exceeding total)
- Query views directly in SQLite to verify pre-computed data

### Security Checks
- Verify passwords are hashed in DB (not plaintext)
- Attempt accessing `/student/home` without login → redirected
- Attempt accessing `/admin/dashboard` as student → access denied
- Submit form without CSRF token → rejected
