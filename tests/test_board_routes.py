def test_get_all_boards(client, one_board):
    response = client.get("/boards")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_get_one_board(client, one_board):
    response = client.get("/boards/1")

    assert response.status_code == 200
    assert response.get_json()["title"] == "Pick-me-up Quotes"


def test_get_one_board_not_found(client):
    response = client.get("/boards/1")

    assert response.status_code == 404


def test_create_board(client):
    response = client.post("/boards", json={"title": "Affirmations", "owner": "Ada L."})

    assert response.status_code == 201
    assert response.get_json()["title"] == "Affirmations"


def test_create_board_blank_title(client):
    response = client.post("/boards", json={"title": "", "owner": "Ada L."})

    assert response.status_code == 400
