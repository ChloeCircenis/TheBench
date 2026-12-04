from app import create_app
from app.repositories.memory_repository import InMemoryFriendRepository


def test_homepage_loads():
    app = create_app(repository=InMemoryFriendRepository())
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"TheBench" in response.data


def test_homepage_contains_friend_form():
    app = create_app(repository=InMemoryFriendRepository())
    client = app.test_client()

    response = client.get("/")

    assert b'id="friend-form"' in response.data
    assert b'name="nickname"' in response.data
