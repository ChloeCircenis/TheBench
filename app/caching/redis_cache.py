
import json
import logging

from redis.exceptions import RedisError


logger = logging.getLogger(__name__)


class RedisCache:

    def __init__(self, client, ttl=60):
        self._client = client
        self._ttl = ttl

    def get(self, key):
        try:
            value = self._client.get(key)
            return json.loads(value) if value is not None else None

        except (RedisError, ValueError):
            logger.warning("Cache retrieval failed")
            return None

    def set(self, key, value):
        try:
            self._client.setex(
                key,
                self._ttl,
                json.dumps(value)
            )

        except RedisError:
            logger.warning("Cache write failed")

    def delete(self, key):
        try:
            self._client.delete(key)

        except RedisError:
            logger.warning("Cache invalidation failed")
