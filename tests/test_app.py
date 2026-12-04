
from app import create_app
from app.models.friend import Friend
from app.repositories.memory_repository import InMemoryFriendRepository


def test_repository_injection():
    repository = InMemoryFriendRepository()
    repository.save(Friend("Alex", 4, 5, 3, 4, 5))

    app = create_app(repository=repository)
    client = app.test_client()

    response = client.get("/api/friends/Alex")

    assert response.status_code == 200
    assert response.get_json()["nickname"] == "Alex"


def test_api_writes_to_injected_repository():
    repository = InMemoryFriendRepository()
    app = create_app(repository=repository)
    client = app.test_client()

    response = client.post("/api/friends", json={
        "nickname": "Sam",
        "emotional_support": 4,
        "trust": 5,
        "reliability": 3,
        "reciprocity": 4,
        "quality_time": 5
    })

    assert response.status_code == 201
    assert repository.get("Sam") is not None
