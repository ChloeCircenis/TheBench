
from app.models.friend import Friend
from app.repositories.friend_repository import FriendRepository


class InMemoryFriendRepository(FriendRepository):

    def __init__(self):
        self._friends = {}

    def save(self, friend: Friend):
        self._friends[friend.nickname] = friend

    def get(self, nickname: str):
        return self._friends.get(nickname)

    def get_all(self):
        return list(self._friends.values())

    def delete(self, nickname: str):
        self._friends.pop(nickname, None)

    def replace(self, nickname: str, friend: Friend):
        del self._friends[nickname]
        self._friends[friend.nickname] = friend
