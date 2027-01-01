from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import db


class Board(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user: Mapped["User"] = relationship()
    image_url: Mapped[str | None] = mapped_column(String)
    image_key: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    cards: Mapped[list["Card"]] = relationship(back_populates="board")

    def to_dict(self):
        return {
            "board_id": self.id,
            "title": self.title,
            "owner": self.user.username,
            "user_id": self.user_id,
            "image_url": self.image_url,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        return cls(title=data["title"].strip(), user_id=data["user_id"])
