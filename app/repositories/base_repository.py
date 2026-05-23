"""
Base Repository — generic CRUD operations for any SQLAlchemy model.

Subclass and set ``model`` to gain basic get / list / create / update /
delete behaviour without rewriting boilerplate.
"""

from __future__ import annotations

from typing import Any, TypeVar, Type, Optional

from app.extensions import db

T = TypeVar("T", bound=db.Model)


class BaseRepository:
    """Thin generic data-access wrapper.

    Subclasses MUST set the ``model`` class attribute::

        class StudentRepository(BaseRepository):
            model = Student
    """

    model: Type[T] = None  # type: ignore[assignment]

    # ── read ──────────────────────────────────────────────────────
    @classmethod
    def get_by_id(cls, record_id: int) -> Optional[T]:
        """Return a single record by primary key, or ``None``."""
        return db.session.get(cls.model, record_id)

    @classmethod
    def get_all(cls) -> list[T]:
        """Return every record (use with care on large tables)."""
        return cls.model.query.all()

    @classmethod
    def filter_by(cls, **kwargs: Any) -> list[T]:
        """Return records matching the given keyword filters."""
        return cls.model.query.filter_by(**kwargs).all()

    @classmethod
    def first(cls, **kwargs: Any) -> Optional[T]:
        """Return the first record matching *kwargs*, or ``None``."""
        return cls.model.query.filter_by(**kwargs).first()

    # ── write ─────────────────────────────────────────────────────
    @classmethod
    def create(cls, **kwargs: Any) -> T:
        """Create a new record and flush (to obtain its PK)."""
        instance = cls.model(**kwargs)
        db.session.add(instance)
        db.session.flush()
        return instance

    @classmethod
    def update(cls, instance: T, **kwargs: Any) -> T:
        """Update fields on *instance* and flush."""
        for key, value in kwargs.items():
            setattr(instance, key, value)
        db.session.flush()
        return instance

    @classmethod
    def delete(cls, instance: T) -> None:
        """Remove *instance* from the session."""
        db.session.delete(instance)
        db.session.flush()

    @classmethod
    def commit(cls) -> None:
        """Commit the current transaction."""
        db.session.commit()

    @classmethod
    def rollback(cls) -> None:
        """Roll back the current transaction."""
        db.session.rollback()
