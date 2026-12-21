from flask import Blueprint, Response

from ..db import db
from ..models.card import Card
from ..models.like import Like
from .route_utilities import get_current_user, validate_model

bp = Blueprint("cards_bp", __name__, url_prefix="/cards")


@bp.delete("/<card_id>")
def delete_card(card_id):
    # TODO: return 401 when not logged in (and 403 if only the author may delete), once auth is done.
    card = validate_model(Card, card_id)

    # A like can't exist without its card, so remove the card's likes first.
    for like in card.likes:
        db.session.delete(like)
    db.session.delete(card)
    db.session.commit()

    return Response(status=204)


@bp.patch("/<card_id>/like")
def toggle_like(card_id):
    user = get_current_user()
    card = validate_model(Card, card_id)

    my_likes = [like for like in card.likes if like.user_id == user.id]
    if my_likes:
        # Already liked, so this click unlikes it.
        for like in my_likes:
            db.session.delete(like)
    else:
        db.session.add(Like(user=user, card=card))
    db.session.commit()

    return card.to_dict(user)
