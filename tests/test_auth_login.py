from app.extensions import db
from app.models import User, Student, Teacher, Admin


def create_user(role: str, username: str, password: str):
    user = User(username=username, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    if role == "student":
        db.session.add(Student(
            user_id=user.id,
            roll_no=f"R-{username}",
            name=f"Student {username}",
        ))
    elif role == "teacher":
        db.session.add(Teacher(
            user_id=user.id,
            teacher_code=f"T-{username}",
            name=f"Teacher {username}",
        ))
    elif role == "admin":
        db.session.add(Admin(
            user_id=user.id,
            admin_code=f"A-{username}",
        ))

    db.session.commit()
    return user


def test_login_student_redirects(client):
    create_user("student", "s1", "pass123")
    resp = client.post(
        "/auth/login/student",
        data={"username": "s1", "password": "pass123"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/student/home")


def test_login_teacher_redirects(client):
    create_user("teacher", "t1", "pass123")
    resp = client.post(
        "/auth/login/teacher",
        data={"username": "t1", "password": "pass123"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/teacher/home")


def test_login_admin_redirects(client):
    create_user("admin", "a1", "pass123")
    resp = client.post(
        "/auth/login/admin",
        data={"username": "a1", "password": "pass123"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/dashboard")
