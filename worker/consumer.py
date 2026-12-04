
import json
import logging
import time


logger = logging.getLogger(__name__)


class AnalyticsConsumer:

    def __init__(self, repository, analytics, storage, cache=None):
        self._repository = repository
        self._analytics = analytics
        self._storage = storage
        self._cache = cache

    def process_message(
        self, channel, method, properties, body
    ):
        try:
            message = json.loads(body)

            if (
                not isinstance(message, dict)
                or message.get("event") != "friends_updated"
            ):
                raise ValueError("Unknown event")

        except (ValueError, UnicodeError):
            logger.warning("Invalid analytics message")

            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=False
            )
            return

        try:
            friends = self._repository.get_all()

            results = self._analytics.calculate(friends)

            self._storage.save(results)
            
            if self._cache is not None:
                self._cache.delete("analytics")

        except Exception:
            logger.exception("Analytics processing failed")

            time.sleep(2)

            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=True
            )
            return

        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )
