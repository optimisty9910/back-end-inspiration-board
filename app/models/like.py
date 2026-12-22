from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import db


class Like(db.Model):
    # A user can like a card only once.
    __table_args__ = (UniqueConstraint("user_id", "card_id", name="like_user_id_card_id_key"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user: Mapped["User"] = relationship()
    card_id: Mapped[int] = mapped_column(ForeignKey("card.id"))
    card: Mapped["Card"] = relationship(back_populates="likes")
