"""Department model — academic departments like SE, AI, DS, CY."""

from app.extensions import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), unique=True, nullable=False)  # e.g. 'SE'
    name = db.Column(db.String(100), nullable=False)  # e.g. 'Software Engineering'

    def __repr__(self) -> str:
        return f"<Department {self.code} – {self.name}>"
