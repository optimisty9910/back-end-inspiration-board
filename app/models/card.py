from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import db

if TYPE_CHECKING:
    from .board import Board
    from .like import Like
    from .user import User

MAX_MESSAGE_LENGTH = 40


class Card(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message: Mapped[str] = mapped_column(String(MAX_MESSAGE_LENGTH))
    board_id: Mapped[int] = mapped_column(ForeignKey("board.id"))
    board: Mapped["Board"] = relationship(back_populates="cards")
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), nullable=True)
    user: Mapped["User | None"] = relationship()
    likes: Mapped[list["Like"]] = relationship(
        back_populates="card", cascade="all, delete-orphan"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def to_dict(self):
        return {
            "card_id": self.id,
            "message": self.message,
            "likes_count": len(self.likes),
            "liked_by_me": False,
            "user_id": self.user_id,
            "board_id": self.board_id,
        }
