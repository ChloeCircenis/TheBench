
from abc import ABC, abstractmethod
from app.models.friend import Friend


class FriendRepository(ABC):

    @abstractmethod
    def save(self, friend: Friend):
        pass

    @abstractmethod
    def get(self, nickname: str):
        pass

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def delete(self, nickname: str):
        pass

    @abstractmethod
    def replace(self, nickname: str, friend: Friend):
        pass
