import pytest
from app import create_app
from app.repositories.memory_repository import InMemoryFriendRepository


@pytest.fixture
def client():
    app = create_app(
        repository=InMemoryFriendRepository()
    )
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def friend_data():
    return {
        "nickname": "Alex",
        "emotional_support": 4,
        "trust": 5,
        "reliability": 3,
        "reciprocity": 4,
        "quality_time": 5
    }


def test_add_friend(client, friend_data):
    response = client.post("/api/friends", json=friend_data)

    assert response.status_code == 201
    assert response.get_json()["nickname"] == "Alex"


def test_list_friends(client, friend_data):
    client.post("/api/friends", json=friend_data)

    response = client.get("/api/friends")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_duplicate_friend(client, friend_data):
    client.post("/api/friends", json=friend_data)

    response = client.post("/api/friends", json=friend_data)

    assert response.status_code == 409


def test_invalid_friend(client, friend_data):
    friend_data["trust"] = 6

    response = client.post("/api/friends", json=friend_data)

    assert response.status_code == 400

def test_get_friend(client, friend_data):
    client.post("/api/friends", json=friend_data)

    response = client.get("/api/friends/Alex")

    assert response.status_code == 200
    assert response.get_json() == friend_data


def test_get_nonexistent_friend(client):
    response = client.get("/api/friends/Unknown")

    assert response.status_code == 404


def test_update_friend(client, friend_data):
    client.post("/api/friends", json=friend_data)

    friend_data["trust"] = 3
    response = client.put("/api/friends/Alex", json=friend_data)

    assert response.status_code == 200
    assert response.get_json()["trust"] == 3
    assert client.get("/api/friends/Alex").get_json()["trust"] == 3


def test_update_nonexistent_friend(client, friend_data):
    response = client.put("/api/friends/Unknown", json=friend_data)

    assert response.status_code == 404


def test_update_invalid_friend(client, friend_data):
    client.post("/api/friends", json=friend_data)

    friend_data["trust"] = 6
    response = client.put("/api/friends/Alex", json=friend_data)

    assert response.status_code == 400


def test_update_duplicate_nickname(client, friend_data):
    client.post("/api/friends", json=friend_data)

    second_friend = {**friend_data, "nickname": "Sam"}
    client.post("/api/friends", json=second_friend)

    response = client.put("/api/friends/Sam", json=friend_data)

    assert response.status_code == 409


def test_rename_friend(client, friend_data):
    client.post("/api/friends", json=friend_data)

    friend_data["nickname"] = "Sam"
    response = client.put("/api/friends/Alex", json=friend_data)

    assert response.status_code == 200
    assert client.get("/api/friends/Alex").status_code == 404
    assert client.get("/api/friends/Sam").status_code == 200


def test_delete_friend(client, friend_data):
    client.post("/api/friends", json=friend_data)

    response = client.delete("/api/friends/Alex")

    assert response.status_code == 204
    assert client.get("/api/friends/Alex").status_code == 404


def test_delete_nonexistent_friend(client):
    response = client.delete("/api/friends/Unknown")

    assert response.status_code == 404
