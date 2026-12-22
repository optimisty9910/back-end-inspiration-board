from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import db


class Like(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user: Mapped["User"] = relationship()
    card_id: Mapped[int] = mapped_column(ForeignKey("card.id"))
    card: Mapped["Card"] = relationship(back_populates="likes")
