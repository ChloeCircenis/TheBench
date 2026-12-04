from app.observers.observer import Observer
from app.messaging.publisher import MessagePublisher


class AnalyticsObserver(Observer):

    def __init__(self, publisher: MessagePublisher):
        self._publisher = publisher

    def update(self):
        self._publisher.publish({
            "event": "friends_updated"
        })