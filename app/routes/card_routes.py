from flask import Blueprint, Response, request

from ..constants import MAX_MESSAGE_LENGTH
from ..db import db
from ..models.card import Card
from ..models.like import Like
from .route_utilities import (
    error_response,
    get_current_user,
    validate_max_length,
    validate_model,
    validate_required_strings,
)

bp = Blueprint("cards_bp", __name__, url_prefix="/cards")


@bp.patch("/<card_id>")
def edit_card(card_id):
    user = get_current_user()
    card = validate_model(Card, card_id)

    if card.user_id != user.id:
        error_response(403, "forbidden", "You can only edit your own cards.")

    data = request.get_json(silent=True)
    validate_required_strings(data, ["message"])
    message = data["message"].strip()
    validate_max_length(message, MAX_MESSAGE_LENGTH, "message")

    card.message = message
    db.session.commit()

    return card.to_dict(user)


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
