from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import db

if TYPE_CHECKING:
    from .card import Card
    from .user import User


class Like(db.Model):
    __table_args__ = (UniqueConstraint("user_id", "card_id", name="uq_like_user_card"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user: Mapped["User"] = relationship()
    card_id: Mapped[int] = mapped_column(ForeignKey("card.id"))
    card: Mapped["Card"] = relationship(back_populates="likes")
