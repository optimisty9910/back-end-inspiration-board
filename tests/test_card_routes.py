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
            "board_id": 1,
        }
    ]


def test_get_cards_board_not_found(client):
    response = client.get("/boards/1/cards")

    assert response.status_code == 404


def test_create_card(client, one_board):
    response = client.post("/boards/1/cards", json={"message": "Effort won't betray you"})

    assert response.status_code == 201
    assert response.get_json()["message"] == "Effort won't betray you"
    assert response.get_json()["board_id"] == 1


def test_create_card_blank_message(client, one_board):
    response = client.post("/boards/1/cards", json={"message": ""})

    assert response.status_code == 400


def test_create_card_message_too_long(client, one_board):
    response = client.post("/boards/1/cards", json={"message": "a" * 41})

    assert response.status_code == 400


def test_create_card_board_not_found(client):
    response = client.post("/boards/1/cards", json={"message": "Hello"})

    assert response.status_code == 404


def test_delete_card(client, one_card):
    response = client.delete("/cards/1")

    assert response.status_code == 204
    assert client.get("/boards/1/cards").get_json() == []


def test_delete_card_not_found(client):
    response = client.delete("/cards/1")

    assert response.status_code == 404
