
import json
from unittest.mock import Mock

from app.caching.redis_cache import RedisCache


def test_cache_set():
    client = Mock()
    cache = RedisCache(client)

    cache.set("analytics", {"total_friends": 3})

    client.setex.assert_called_once_with(
        "analytics",
        60,
        json.dumps({"total_friends": 3})
    )


def test_cache_hit():
    client = Mock()
    client.get.return_value = '{"total_friends": 3}'

    cache = RedisCache(client)

    assert cache.get("analytics") == {"total_friends": 3}


def test_cache_miss():
    client = Mock()
    client.get.return_value = None

    cache = RedisCache(client)

    assert cache.get("analytics") is None


def test_cache_invalidation():
    client = Mock()
    cache = RedisCache(client)

    cache.delete("analytics")

    client.delete.assert_called_once_with("analytics")
