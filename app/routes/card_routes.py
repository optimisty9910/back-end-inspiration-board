from flask import Blueprint, Response

from ..db import db
from ..models.card import Card
from ..models.like import Like
from .route_utilities import error_response, get_current_user, validate_model

bp = Blueprint("cards_bp", __name__, url_prefix="/cards")


@bp.delete("/<card_id>")
def delete_card(card_id):
    user = get_current_user()
    card = validate_model(Card, card_id)

    # The card's creator or the board's owner may delete it.
    if user.id not in (card.user_id, card.board.user_id):
        error_response(403, "forbidden", "You can only delete your own cards.")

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
        for like in my_likes:
            db.session.delete(like)
    else:
        db.session.add(Like(user=user, card=card))
    db.session.commit()

    return card.to_dict(user)
