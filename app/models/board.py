from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db import db


class Board(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String)
    owner: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def to_dict(self):
        return {
            "board_id": self.id,
            "title": self.title,
            "owner": self.owner,
            "created_at": self.created_at.isoformat(),}

    @classmethod
    def from_dict(cls, record_data):
        return cls(
            title=record_data["title"],
            owner=record_data["owner"]
        )