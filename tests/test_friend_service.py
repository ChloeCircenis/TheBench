
import pytest
from app.models.friend import Friend
from app.services.friend_service import FriendService


@pytest.fixture
def service():
    return FriendService()


@pytest.fixture
def friend():
    return Friend(
        nickname="Alex",
        emotional_support=4,
        trust=5,
        reliability=3,
        reciprocity=4,
        quality_time=5,
    )


def test_add_friend(service, friend):
    service.add_friend(friend)

    assert service.get_friend("Alex") == friend


def test_duplicate_nickname(service, friend):
    service.add_friend(friend)

    with pytest.raises(ValueError):
        service.add_friend(friend)


def test_get_nonexistent_friend(service):
    assert service.get_friend("Unknown") is None


def test_delete_friend(service, friend):
    service.add_friend(friend)
    service.delete_friend("Alex")

    assert service.get_friend("Alex") is None


def test_list_friends(service, friend):
    service.add_friend(friend)

    assert service.list_friends() == [friend]

def test_update_friend(service, friend):
    service.add_friend(friend)

    updated_friend = Friend(
        nickname="Alex",
        emotional_support=5,
        trust=5,
        reliability=4,
        reciprocity=4,
        quality_time=5,
    )

    service.update_friend("Alex", updated_friend)

    assert service.get_friend("Alex") == updated_friend
    assert service.get_friend("Alex").calculate_score() == 4.6


def test_update_nonexistent_friend(service, friend):
    with pytest.raises(ValueError):
        service.update_friend("Unknown", friend)


def test_update_duplicate_nickname(service, friend):
    service.add_friend(friend)

    second_friend = Friend("Sam", 3, 3, 3, 3, 3)
    service.add_friend(second_friend)

    with pytest.raises(ValueError):
        service.update_friend("Sam", friend)