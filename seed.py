"""Fill the database with sample users, boards, cards and likes.

Run it with:  python seed.py

It only adds what is missing, so running it again won't make duplicates.
"""
from dotenv import load_dotenv

from app import create_app
from app.db import db
from app.models.board import Board
from app.models.card import Card
from app.models.like import Like
from app.models.user import User

USERS = ["ada@example.com", "grace@example.com", "katherine@example.com"]

# board title -> (creator email, card messages)
BOARDS = {
    "Pick-me-up Quotes": (
        "ada@example.com",
        [
            "Effort won't betray you.",
            "You have good taste in computers.",
            "You are bright and a shining star",
        ],
    ),
    "Affirmations": (
        "grace@example.com",
        [
            "I am capable of amazing things",
            "Small steps still move me forward",
        ],
    ),
    "Wisdom for the Ages": (
        "katherine@example.com",
        [
            "Where focus goes, energy flows",
            "A goal is a dream with a plan",
        ],
    ),
}

# (email, card message) pairs
LIKES = [
    ("grace@example.com", "Effort won't betray you."),
    ("katherine@example.com", "Effort won't betray you."),
    ("ada@example.com", "I am capable of amazing things"),
    ("katherine@example.com", "I am capable of amazing things"),
    ("ada@example.com", "Where focus goes, energy flows"),
]


def get_or_create_user(email):
    user = db.session.scalar(db.select(User).where(User.email == email))
    if user is None:
        user = User.from_email(email)
        db.session.add(user)
    return user


def get_or_create_board(title, user):
    board = db.session.scalar(db.select(Board).where(Board.title == title))
    if board is None:
        board = Board(title=title, user=user)
        db.session.add(board)
    return board


def get_or_create_card(message, board, user):
    card = db.session.scalar(
        db.select(Card).where(Card.message == message, Card.board_id == board.id)
    )
    if card is None:
        card = Card(message=message, board=board, user=user)
        db.session.add(card)
    return card


def seed():
    users = {email: get_or_create_user(email) for email in USERS}
    db.session.flush()

    cards = {}
    for title, (email, messages) in BOARDS.items():
        board = get_or_create_board(title, users[email])
        db.session.flush()
        for message in messages:
            cards[message] = get_or_create_card(message, board, users[email])
    db.session.flush()

    for email, message in LIKES:
        user, card = users[email], cards[message]
        if not card.is_liked_by(user):
            db.session.add(Like(user=user, card=card))

    db.session.commit()


if __name__ == "__main__":
    load_dotenv()
    app = create_app()
    with app.app_context():
        seed()
        print(
            f"Seeded: {db.session.query(User).count()} users, "
            f"{db.session.query(Board).count()} boards, "
            f"{db.session.query(Card).count()} cards, "
            f"{db.session.query(Like).count()} likes."
        )
