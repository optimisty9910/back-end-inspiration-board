from flask import Blueprint, request

from ..db import db
from ..models.board import Board
from .route_utilities import validate_model, validate_required_strings

bp = Blueprint("boards_bp", __name__, url_prefix="/boards")


@bp.get("")
def get_all_boards():
    query = db.select(Board).order_by(Board.id)
    boards = db.session.scalars(query)
    return [board.to_dict() for board in boards]


@bp.post("")
def create_board():
    data = request.get_json(silent=True)
    validate_required_strings(data, ["title", "owner"])

    board = Board(title=data["title"].strip(), owner=data["owner"].strip())
    db.session.add(board)
    db.session.commit()

    return board.to_dict(), 201


@bp.get("/<board_id>")
def get_one_board(board_id):
    board = validate_model(Board, board_id)
    return board.to_dict()
