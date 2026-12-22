from flask import Blueprint, request

from ..constants import MAX_MESSAGE_LENGTH, MAX_TITLE_LENGTH
from ..db import db
from ..models.board import Board
from ..models.card import Card
from .route_utilities import (
    find_current_user,
    get_current_user,
    validate_max_length,
    validate_model,
    validate_required_strings,
)

bp = Blueprint("boards_bp", __name__, url_prefix="/boards")


@bp.get("")
def get_all_boards():
    query = db.select(Board).order_by(Board.id)
    boards = db.session.scalars(query)
    return [board.to_dict() for board in boards]


@bp.post("")
def create_board():
    user = get_current_user()
    data = request.get_json(silent=True)
    validate_required_strings(data, ["title"])
    title = data["title"].strip()
    validate_max_length(title, MAX_TITLE_LENGTH, "title")

    board = Board.from_dict({"title": title, "user_id": user.id})
    db.session.add(board)
    db.session.commit()

    return board.to_dict(), 201


@bp.get("/<board_id>")
def get_one_board(board_id):
    board = validate_model(Board, board_id)
    return board.to_dict()


@bp.get("/<board_id>/cards")
def get_cards_for_board(board_id):
    board = validate_model(Board, board_id)
    user = find_current_user()
    cards = sorted(board.cards, key=lambda card: card.id)
    return [card.to_dict(user) for card in cards]


@bp.post("/<board_id>/cards")
def create_card(board_id):
    user = get_current_user()
    board = validate_model(Board, board_id)
    data = request.get_json(silent=True)
    validate_required_strings(data, ["message"])

    message = data["message"].strip()
    validate_max_length(message, MAX_MESSAGE_LENGTH, "message")

    card = Card.from_dict({"message": message, "board_id": board.id, "user_id": user.id})
    db.session.add(card)
    db.session.commit()

    return card.to_dict(), 201
