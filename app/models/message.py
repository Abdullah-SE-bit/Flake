"""Message model — direct messages between users."""

from sqlalchemy.sql import func

from app.extensions import db


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    receiver_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    body = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, server_default=func.now())
    is_read = db.Column(db.Boolean, default=False)

    # ── relationships (disambiguated with foreign_keys) ───────────────
    sender = db.relationship(
        "User", foreign_keys=[sender_id], backref="sent_messages"
    )
    receiver = db.relationship(
        "User", foreign_keys=[receiver_id], backref="received_messages"
    )

    def __repr__(self) -> str:
        return (
            f"<Message {self.id} from={self.sender_id} "
            f"to={self.receiver_id}>"
        )
