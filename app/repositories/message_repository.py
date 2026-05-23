"""Message repository."""

from sqlalchemy import or_, and_, func
from app.models.message import Message
from app.repositories.base_repository import BaseRepository


class MessageRepository(BaseRepository):
    model = Message

    @classmethod
    def get_conversation(cls, user_a_id: int, user_b_id: int):
        """Return all messages between two users, ordered by timestamp."""
        return cls.model.query.filter(
            or_(
                and_(Message.sender_id == user_a_id, Message.receiver_id == user_b_id),
                and_(Message.sender_id == user_b_id, Message.receiver_id == user_a_id),
            )
        ).order_by(Message.timestamp.asc()).all()

    @classmethod
    def get_contacts(cls, user_id: int):
        """Return distinct user IDs that have exchanged messages with *user_id*."""
        sent = cls.model.query.filter_by(sender_id=user_id)\
            .with_entities(Message.receiver_id).distinct()
        received = cls.model.query.filter_by(receiver_id=user_id)\
            .with_entities(Message.sender_id).distinct()
        contact_ids = {row[0] for row in sent.union(received).all()}
        contact_ids.discard(user_id)
        return list(contact_ids)

    @classmethod
    def get_unread_count(cls, user_id: int) -> int:
        return cls.model.query.filter_by(
            receiver_id=user_id, is_read=False
        ).count()

    @classmethod
    def mark_read(cls, sender_id: int, receiver_id: int):
        cls.model.query.filter_by(
            sender_id=sender_id, receiver_id=receiver_id, is_read=False
        ).update({"is_read": True})
