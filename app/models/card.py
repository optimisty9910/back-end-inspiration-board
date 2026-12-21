from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import db

if TYPE_CHECKING:
    from .board import Board

MAX_MESSAGE_LENGTH = 40


class Card(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message: Mapped[str] = mapped_column(String(MAX_MESSAGE_LENGTH))
    likes_count: Mapped[int] = mapped_column(default=0)
    board_id: Mapped[int] = mapped_column(ForeignKey("board.id"))
    board: Mapped["Board"] = relationship(back_populates="cards")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def to_dict(self):
        return {
            "card_id": self.id,
            "message": self.message,
            "likes_count": self.likes_count,
            # TODO: fill these in once users and login exist.
            "liked_by_me": False,
            "user_id": None,
            "board_id": self.board_id,
        }
