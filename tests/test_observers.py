import pytest
from unittest.mock import Mock
from app.models.friend import Friend
from app.services.friend_service import FriendService
from app.observers.analytics_observer import AnalyticsObserver


@pytest.fixture
def friend():
    return Friend("Alex", 4, 5, 3, 4, 5)


@pytest.fixture
def observer():
    return Mock()


@pytest.fixture
def service(observer):
    service = FriendService()
    service.attach(observer)
    return service


def test_add_notifies_observer(service, observer, friend):
    service.add_friend(friend)

    observer.update.assert_called_once_with()


def test_update_notifies_observer(service, observer, friend):
    service.add_friend(friend)
    observer.reset_mock()

    service.update_friend("Alex", friend)

    observer.update.assert_called_once_with()


def test_delete_notifies_observer(service, observer, friend):
    service.add_friend(friend)
    observer.reset_mock()

    service.delete_friend("Alex")

    observer.update.assert_called_once_with()


def test_duplicate_does_not_notify(service, observer, friend):
    service.add_friend(friend)
    observer.reset_mock()

    with pytest.raises(ValueError):
        service.add_friend(friend)

    observer.update.assert_not_called()


def test_detach_observer(service, observer, friend):
    service.detach(observer)
    service.add_friend(friend)

    observer.update.assert_not_called()


def test_multiple_observers(service, observer, friend):
    second_observer = Mock()
    service.attach(second_observer)

    service.add_friend(friend)

    observer.update.assert_called_once()
    second_observer.update.assert_called_once()


def test_analytics_observer():
    publisher = Mock()
    observer = AnalyticsObserver(publisher)

    observer.update()

    publisher.publish.assert_called_once_with({
        "event": "friends_updated"
    })


def test_observer_failure_preserves_friend(service, observer, friend):
    observer.update.side_effect = RuntimeError("RabbitMQ unavailable")

    service.add_friend(friend)

    assert service.get_friend("Alex") == friend


def test_delete_nonexistent_does_not_notify(service, observer):
    service.delete_friend("Unknown")

    observer.update.assert_not_called()

def test_flask_publishes_event(friend):
    from dataclasses import asdict
    from app import create_app
    from app.repositories.memory_repository import (
        InMemoryFriendRepository
    )

    publisher = Mock()

    app = create_app(
        repository=InMemoryFriendRepository(),
        publisher=publisher
    )

    client = app.test_client()

    response = client.post(
        "/api/friends",
        json=asdict(friend)
    )

    assert response.status_code == 201

    publisher.publish.assert_called_once_with({
        "event": "friends_updated"
    })