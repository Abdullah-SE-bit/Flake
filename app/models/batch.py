"""Batch model — admission year cohorts (e.g. batch '22' → year 2022)."""

from app.extensions import db


class Batch(db.Model):
    __tablename__ = "batches"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), unique=True, nullable=False)  # e.g. '22'
    year = db.Column(db.Integer, nullable=False)  # e.g. 2022

    def __repr__(self) -> str:
        return f"<Batch {self.code} ({self.year})>"
