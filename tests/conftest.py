import os

import pytest
from dotenv import load_dotenv

from app import create_app
from app.db import db
from app.models.board import Board
from app.models.card import Card
from app.models.user import User

load_dotenv()


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": os.environ.get("SQLALCHEMY_TEST_DATABASE_URI"),
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def one_board(app):
    owner = User.from_email("ada@example.com")
    db.session.add(Board(title="Pick-me-up Quotes", user=owner))
    db.session.commit()


@pytest.fixture
def one_card(app, one_board):
    db.session.add(Card(message="You are a shining star", board_id=1))
    db.session.commit()
