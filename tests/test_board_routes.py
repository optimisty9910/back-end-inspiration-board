def test_get_all_boards(client, one_board):
    response = client.get("/boards")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_get_one_board(client, one_board):
    response = client.get("/boards/1")

    assert response.status_code == 200
    assert response.get_json()["title"] == "Pick-me-up Quotes"
    assert response.get_json()["owner"] == "ada"


def test_get_one_board_not_found(client):
    response = client.get("/boards/1")

    assert response.status_code == 404


def test_create_board(client):
    response = client.post(
        "/boards",
        json={"title": "Affirmations"},
        headers={"X-User-Email": "nada@example.com"},
    )

    assert response.status_code == 201
    assert response.get_json()["title"] == "Affirmations"
    assert response.get_json()["owner"] == "nada"
    assert response.get_json()["user_id"] == 1


def test_create_board_blank_title(client):
    response = client.post(
        "/boards", json={"title": ""}, headers={"X-User-Email": "nada@example.com"}
    )

    assert response.status_code == 400


def test_create_board_not_logged_in(client):
    response = client.post("/boards", json={"title": "Affirmations"})

    assert response.status_code == 401
    assert response.get_json()["code"] == "not_logged_in"


def test_create_board_title_too_long(client):
    response = client.post(
        "/boards", json={"title": "a" * 41}, headers={"X-User-Email": "nada@example.com"}
    )

    assert response.status_code == 400
    assert response.get_json()["code"] == "invalid_data"


def test_create_board_title_at_max_length(client):
    response = client.post(
        "/boards", json={"title": "a" * 40}, headers={"X-User-Email": "nada@example.com"}
    )

    assert response.status_code == 201
