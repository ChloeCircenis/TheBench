from unittest.mock import Mock

from app import create_app
from app.repositories.memory_repository import (
    InMemoryFriendRepository
)


def test_get_analytics():
    repository = Mock()
    repository.get.return_value = {"total_friends": 3}

    app = create_app(
        repository=InMemoryFriendRepository(),
        analytics_repository=repository
    )

    response = app.test_client().get("/api/analytics")

    assert response.status_code == 200
    assert response.get_json() == {"total_friends": 3}


def test_analytics_pending():
    repository = Mock()
    repository.get.return_value = None

    app = create_app(
        repository=InMemoryFriendRepository(),
        analytics_repository=repository
    )

    response = app.test_client().get("/api/analytics")

    assert response.status_code == 202