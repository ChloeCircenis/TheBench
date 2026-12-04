from abc import ABC, abstractmethod


class MessagePublisher(ABC):

    @abstractmethod
    def publish(self, message: dict):
        pass