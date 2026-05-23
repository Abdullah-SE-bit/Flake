"""Section model — class sections (A, B, C …)."""

from app.extensions import db


class Section(db.Model):
    __tablename__ = "sections"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(10), unique=True, nullable=False)  # e.g. 'A'

    def __repr__(self) -> str:
        return f"<Section {self.name}>"
