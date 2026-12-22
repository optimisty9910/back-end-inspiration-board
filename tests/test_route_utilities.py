import pytest
from werkzeug.exceptions import HTTPException

from app.db import db
from app.models.user import User
from app.routes.route_utilities import get_current_user


def test_get_current_user_creates_new_user(app):
    with app.test_request_context(headers={"X-User-Email": "nada@example.com"}):
        user = get_current_user()

    assert user.id == 1
    assert user.email == "nada@example.com"
    assert user.username == "nada"
    assert db.session.scalars(db.select(User)).all() == [user]


def test_get_current_user_returns_existing_user(app):
    db.session.add(User.from_email("nada@example.com"))
    db.session.commit()

    with app.test_request_context(headers={"X-User-Email": " Nada@Example.com "}):
        user = get_current_user()

    assert user.id == 1
    assert len(db.session.scalars(db.select(User)).all()) == 1


def test_get_current_user_missing_header(app):
    with app.test_request_context():
        with pytest.raises(HTTPException) as error:
            get_current_user()

    assert error.value.response.status_code == 401
    assert error.value.response.get_json()["code"] == "not_logged_in"


def test_get_current_user_invalid_email(app):
    with app.test_request_context(headers={"X-User-Email": "not-an-email"}):
        with pytest.raises(HTTPException) as error:
            get_current_user()

    assert error.value.response.status_code == 400
