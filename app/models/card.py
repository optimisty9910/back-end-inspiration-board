from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..constants import MAX_MESSAGE_LENGTH
from ..db import db


class Card(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message: Mapped[str] = mapped_column(String(MAX_MESSAGE_LENGTH))
    board_id: Mapped[int] = mapped_column(ForeignKey("board.id"))
    board: Mapped["Board"] = relationship(back_populates="cards")
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), nullable=True)
    user: Mapped["User | None"] = relationship()
    likes: Mapped[list["Like"]] = relationship(back_populates="card")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def to_dict(self, user=None):
        return {
            "card_id": self.id,
            "message": self.message,
            "likes_count": len(self.likes),
            "liked_by_me": self.is_liked_by(user),
            "user_id": self.user_id,
            "author": self.user.username if self.user else None,
            "can_delete": self.can_be_deleted_by(user),
            "board_id": self.board_id,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            message=data["message"].strip(),
            board_id=data["board_id"],
            user_id=data["user_id"],
        )

    def is_liked_by(self, user):
        if user is None:
            return False
        return any(like.user_id == user.id for like in self.likes)

    def can_be_deleted_by(self, user):
        if user is None:
            return False
        return user.id in (self.user_id, self.board.user_id)
