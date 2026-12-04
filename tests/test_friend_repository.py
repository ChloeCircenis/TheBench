
import pytest
from app.models.friend import Friend
from app.repositories.memory_repository import InMemoryFriendRepository


@pytest.fixture
def repository():
    return InMemoryFriendRepository()


@pytest.fixture
def friend():
    return Friend("Alex", 4, 5, 3, 4, 5)


def test_save_friend(repository, friend):
    repository.save(friend)

    assert repository.get("Alex") == friend


def test_get_nonexistent_friend(repository):
    assert repository.get("Unknown") is None


def test_get_all_friends(repository, friend):
    repository.save(friend)

    assert repository.get_all() == [friend]


def test_delete_friend(repository, friend):
    repository.save(friend)
    repository.delete("Alex")

    assert repository.get("Alex") is None


def test_replace_friend(repository, friend):
    repository.save(friend)

    updated = Friend("Sam", 5, 5, 5, 5, 5)
    repository.replace("Alex", updated)

    assert repository.get("Alex") is None
    assert repository.get("Sam") == updated
