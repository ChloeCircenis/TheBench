import logging
from app.models.friend import Friend
from app.repositories.friend_repository import FriendRepository
from app.repositories.memory_repository import InMemoryFriendRepository
from app.observers.observer import Observer


logger = logging.getLogger(__name__)


class FriendService:

    def __init__(self, repository: FriendRepository = None):
        self._repository = (
            repository if repository is not None
            else InMemoryFriendRepository()
        )

        self._observers = []

    def attach(self, observer: Observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify(self):
        for observer in self._observers.copy():
            try:
                observer.update()
            except Exception:
                logger.exception("Observer notification failed")

    def add_friend(self, friend: Friend):
        if self._repository.get(friend.nickname) is not None:
            raise ValueError("Nickname already exists.")

        self._repository.save(friend)
        self._notify()

    def get_friend(self, nickname: str):
        return self._repository.get(nickname)

    def delete_friend(self, nickname: str):
        if self._repository.get(nickname) is not None:
            self._repository.delete(nickname)
            self._notify()

    def list_friends(self):
        return self._repository.get_all()

    def update_friend(self, nickname: str, updated_friend: Friend):
        if self._repository.get(nickname) is None:
            raise ValueError("Friend does not exist.")

        if (
            updated_friend.nickname != nickname
            and self._repository.get(updated_friend.nickname) is not None
        ):
            raise ValueError("Nickname already exists.")

        self._repository.replace(nickname, updated_friend)
        self._notify()
