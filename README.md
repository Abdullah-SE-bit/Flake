# FLAKE Student Portal

FLAKE is a university portal built with Flask and SQLite. It provides role-based access for students, teachers, and admins with modules for attendance, courses, marks, announcements, messaging, feedback, and timetables.

## Table of contents
- Overview
- Tech stack
- Flask features used
- SQLite features used
- Project structure
- Getting started (Linux and Windows)
- Database setup and seeding
- Migrations (optional)
- Populate timetable (optional)
- Tests
- Environment variables
- Troubleshooting

## Overview
- Role-based dashboards for admin, teacher, and student
- Academic management for departments, batches, sections, courses, and enrollments
- Attendance sessions and records
- Marks, passed courses, and transcript-style data
- Announcements, messaging inbox, and feedback workflows
- Timetable generation and viewing

## Tech stack
- Backend: Flask, Python
- Database: SQLite (file-based) with SQLAlchemy ORM
- Migrations: Alembic via Flask-Migrate
- Auth: Flask-Login and bcrypt password hashing
- Forms and CSRF: Flask-WTF
- Realtime: Flask-SocketIO
- Templating: Jinja2 + HTML + CSS
- Data seeding: pandas + openpyxl (Excel import)
- Testing: pytest

## Flask features used
- App factory pattern in `app.create_app`
- Blueprints for modular routing (auth, student, teacher, admin, messaging)
- Flask-Login for session management and role-based access
- Flask-WTF for form handling and CSRF protection
- Flask-SocketIO for realtime events
- Centralized error handlers and middleware
- Environment-based config with python-dotenv

## SQLite features used
- File-based database for local development
- SQLAlchemy models for schema and relationships
- `db.create_all()` for initial schema setup
- Indexes, views, and triggers applied from `database/*.sql`
- Separate testing database (`sqlite:///test.db`)

## Project structure
```
app/
  models/        # ORM models
  repositories/  # Data access layer
  services/      # Business logic
  routes/        # Flask blueprints
  middleware/    # Auth guard and error handlers
  templates/     # Jinja2 templates
static/          # CSS and static assets
database/        # Seed script, indexes, views, triggers
data/            # Excel data for seeding
tests/           # pytest suite
run.py           # App entry point (SocketIO)
populate_timetable.py
requirements.txt
```

## Getting started (Linux and Windows)

### Prerequisites
- Python 3.8+ (3.10+ recommended)
- Git

### Clone
```bash
git clone https://github.com/<your-username>/Student-Portal-Project.git
cd Student-Portal-Project
```

### Linux (bash)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python database/seed.py
python populate_timetable.py  # optional

python run.py
```

### Windows (PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python database/seed.py
python populate_timetable.py  # optional

python run.py
```

If PowerShell blocks activation, run this once per terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Open the app at: http://127.0.0.1:5000

## Database setup and seeding
The seed script creates tables, imports Excel data from `data/`, and applies SQL scripts for indexes, views, and triggers.

```bash
python database/seed.py
```

Seed defaults:
- Admin user: `A123`
- Admin password: `A123`

If an Excel file is missing, the seeder skips it and continues.

## Migrations (optional)
```bash
flask --app app:create_app db migrate -m "Describe change"
flask --app app:create_app db upgrade
```

## Populate timetable (optional)
```bash
python populate_timetable.py
```

## Tests
```bash
pytest
```

## Environment variables
These are optional. The project loads a `.env` file automatically if present.

```env
SECRET_KEY=change-me
DATABASE_URI=sqlite:///flake.db
UPLOAD_FOLDER=static/uploads
```

## Troubleshooting
- If you want a clean database, delete `flake.db` and re-run the seed script.
- If Excel imports fail, confirm the files exist in `data/` and re-install dependencies.
- If the server port is busy, stop the other process or run Flask on a different port.