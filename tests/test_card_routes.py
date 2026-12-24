import pytest
from sqlalchemy.exc import IntegrityError

from app.db import db
from app.models.like import Like
from app.models.user import User

NADA = {"X-User-Email": "nada@example.com"}


def test_get_cards_for_board(client, one_card):
    response = client.get("/boards/1/cards")

    assert response.status_code == 200
    assert response.get_json() == [
        {
            "card_id": 1,
            "message": "You are a shining star",
            "likes_count": 0,
            "liked_by_me": False,
            "user_id": None,
            "author": None,
            "can_delete": False,
            "board_id": 1,
        }
    ]


def test_get_cards_board_not_found(client):
    response = client.get("/boards/1/cards")

    assert response.status_code == 404


def test_create_card(client, one_board):
    response = client.post(
        "/boards/1/cards",
        json={"message": "Effort won't betray you"},
        headers={"X-User-Email": "nada@example.com"},
    )

    assert response.status_code == 201
    assert response.get_json()["message"] == "Effort won't betray you"
    assert response.get_json()["board_id"] == 1
    assert response.get_json()["user_id"] == 2
    assert response.get_json()["author"] == "nada"
    assert response.get_json()["can_delete"] is True


def test_create_card_not_logged_in(client, one_board):
    response = client.post("/boards/1/cards", json={"message": "Hello"})

    assert response.status_code == 401
    assert response.get_json()["code"] == "not_logged_in"


def test_create_card_blank_message(client, one_board):
    response = client.post("/boards/1/cards", json={"message": ""}, headers=NADA)

    assert response.status_code == 400


def test_create_card_message_too_long(client, one_board):
    response = client.post("/boards/1/cards", json={"message": "a" * 41}, headers=NADA)

    assert response.status_code == 400


def test_create_card_board_not_found(client):
    response = client.post("/boards/1/cards", json={"message": "Hello"}, headers=NADA)

    assert response.status_code == 404


ADA = {"X-User-Email": "ada@example.com"}
JIE = {"X-User-Email": "jie@example.com"}


def nada_card(client):
    """Nada adds a card to Ada's board and gets back its id."""
    response = client.post("/boards/1/cards", json={"message": "Keep going"}, headers=NADA)
    return response.get_json()["card_id"]


def test_delete_own_card(client, one_board):
    card_id = nada_card(client)

    response = client.delete(f"/cards/{card_id}", headers=NADA)

    assert response.status_code == 204
    assert client.get("/boards/1/cards").get_json() == []


def test_board_owner_can_delete_any_card(client, one_card):
    response = client.delete("/cards/1", headers=ADA)

    assert response.status_code == 204
    assert client.get("/boards/1/cards").get_json() == []


def test_delete_card_with_likes(client, one_card):
    db.session.add(Like(user=User.from_email("nada@example.com"), card_id=1))
    db.session.commit()

    response = client.delete("/cards/1", headers=ADA)

    assert response.status_code == 204
    assert db.session.scalars(db.select(Like)).all() == []


def test_delete_someone_elses_card(client, one_board):
    card_id = nada_card(client)

    response = client.delete(f"/cards/{card_id}", headers=JIE)

    assert response.status_code == 403
    assert response.get_json()["code"] == "forbidden"
    assert len(client.get("/boards/1/cards").get_json()) == 1


def test_delete_card_not_logged_in(client, one_card):
    response = client.delete("/cards/1")

    assert response.status_code == 401
    assert response.get_json()["code"] == "not_logged_in"


def test_delete_card_not_found(client):
    response = client.delete("/cards/1", headers=NADA)

    assert response.status_code == 404


def test_edit_card(client, one_board):
    card_id = nada_card(client)

    response = client.patch(f"/cards/{card_id}", json={"message": "  Never give up  "}, headers=NADA)

    assert response.status_code == 200
    assert response.get_json()["message"] == "Never give up"
    assert client.get("/boards/1/cards").get_json()[0]["message"] == "Never give up"


def test_edit_card_keeps_likes(client, one_board):
    card_id = nada_card(client)
    client.patch(f"/cards/{card_id}/like", headers=NADA)

    response = client.patch(f"/cards/{card_id}", json={"message": "Never give up"}, headers=NADA)

    assert response.get_json()["likes_count"] == 1
    assert response.get_json()["liked_by_me"] is True


def test_edit_someone_elses_card(client, one_board):
    card_id = nada_card(client)

    response = client.patch(f"/cards/{card_id}", json={"message": "Hacked"}, headers=JIE)

    assert response.status_code == 403
    assert response.get_json()["code"] == "forbidden"
    assert client.get("/boards/1/cards").get_json()[0]["message"] == "Keep going"


def test_board_owner_cannot_edit_others_card(client, one_board):
    card_id = nada_card(client)

    response = client.patch(f"/cards/{card_id}", json={"message": "Changed"}, headers=ADA)

    assert response.status_code == 403


def test_edit_card_blank_message(client, one_board):
    card_id = nada_card(client)

    response = client.patch(f"/cards/{card_id}", json={"message": "   "}, headers=NADA)

    assert response.status_code == 400


def test_edit_card_message_too_long(client, one_board):
    card_id = nada_card(client)

    response = client.patch(f"/cards/{card_id}", json={"message": "a" * 41}, headers=NADA)

    assert response.status_code == 400
    assert client.get("/boards/1/cards").get_json()[0]["message"] == "Keep going"


def test_edit_card_not_logged_in(client, one_card):
    response = client.patch("/cards/1", json={"message": "Hello"})

    assert response.status_code == 401
    assert response.get_json()["code"] == "not_logged_in"


def test_edit_card_not_found(client):
    response = client.patch("/cards/1", json={"message": "Hello"}, headers=NADA)

    assert response.status_code == 404


def test_like_card(client, one_card):
    response = client.patch("/cards/1/like", headers={"X-User-Email": "nada@example.com"})

    assert response.status_code == 200
    assert response.get_json()["likes_count"] == 1
    assert response.get_json()["liked_by_me"] is True


def test_like_card_twice_unlikes(client, one_card):
    headers = {"X-User-Email": "nada@example.com"}
    client.patch("/cards/1/like", headers=headers)

    response = client.patch("/cards/1/like", headers=headers)

    assert response.status_code == 200
    assert response.get_json()["likes_count"] == 0
    assert response.get_json()["liked_by_me"] is False


def test_like_card_by_two_users(client, one_card):
    client.patch("/cards/1/like", headers={"X-User-Email": "nada@example.com"})

    response = client.patch("/cards/1/like", headers={"X-User-Email": "jie@example.com"})

    assert response.get_json()["likes_count"] == 2
    assert response.get_json()["liked_by_me"] is True


def test_database_allows_one_like_per_user_per_card(client, one_card):
    nada = User.from_email("nada@example.com")
    db.session.add(Like(user=nada, card_id=1))
    db.session.add(Like(user=nada, card_id=1))

    with pytest.raises(IntegrityError):
        db.session.commit()


def test_like_card_not_logged_in(client, one_card):
    response = client.patch("/cards/1/like")

    assert response.status_code == 401
    assert response.get_json()["code"] == "not_logged_in"


def test_like_card_not_found(client):
    response = client.patch("/cards/1/like", headers={"X-User-Email": "nada@example.com"})

    assert response.status_code == 404


def test_get_cards_shows_my_like(client, one_card):
    headers = {"X-User-Email": "nada@example.com"}
    client.patch("/cards/1/like", headers=headers)

    response = client.get("/boards/1/cards", headers=headers)

    assert response.get_json()[0]["likes_count"] == 1
    assert response.get_json()[0]["liked_by_me"] is True


def test_get_cards_someone_else_liked(client, one_card):
    client.patch("/cards/1/like", headers={"X-User-Email": "nada@example.com"})

    response = client.get("/boards/1/cards", headers={"X-User-Email": "jie@example.com"})

    assert response.get_json()[0]["likes_count"] == 1
    assert response.get_json()[0]["liked_by_me"] is False


def test_get_cards_unknown_email_does_not_create_user(client, one_card):
    response = client.get("/boards/1/cards", headers={"X-User-Email": "new@example.com"})

    assert response.status_code == 200
    assert response.get_json()[0]["liked_by_me"] is False
    assert db.session.scalar(db.select(User).where(User.email == "new@example.com")) is None


def test_card_creator_can_delete(client, one_board):
    nada_card(client)

    response = client.get("/boards/1/cards", headers=NADA)

    assert response.get_json()[0]["can_delete"] is True


def test_board_owner_can_delete_others_cards(client, one_board):
    nada_card(client)

    response = client.get("/boards/1/cards", headers=ADA)

    assert response.get_json()[0]["can_delete"] is True


def test_other_user_cannot_delete(client, one_board):
    card_id = nada_card(client)
    client.patch(f"/cards/{card_id}/like", headers=JIE)

    response = client.get("/boards/1/cards", headers=JIE)

    assert response.get_json()[0]["can_delete"] is False


def test_logged_out_cannot_delete(client, one_board):
    nada_card(client)

    response = client.get("/boards/1/cards")

    assert response.get_json()[0]["can_delete"] is False
