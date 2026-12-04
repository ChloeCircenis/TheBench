
from unittest.mock import Mock

from app.services.analytics_service import AnalyticsService


def test_cache_hit():
    repository = Mock()
    cache = Mock()

    cache.get.return_value = {"total_friends": 3}

    service = AnalyticsService(repository, cache)

    assert service.get_analytics() == {"total_friends": 3}

    repository.get.assert_not_called()


def test_cache_miss():
    repository = Mock()
    repository.get.return_value = {"total_friends": 3}

    cache = Mock()
    cache.get.return_value = None

    service = AnalyticsService(repository, cache)

    assert service.get_analytics() == {"total_friends": 3}

    repository.get.assert_called_once()
    cache.set.assert_called_once_with(
        "analytics", {"total_friends": 3}
    )


def test_no_analytics_available():
    repository = Mock()
    repository.get.return_value = None

    cache = Mock()
    cache.get.return_value = None

    service = AnalyticsService(repository, cache)

    assert service.get_analytics() is None
    cache.set.assert_not_called()


def test_analytics_without_cache():
    repository = Mock()
    repository.get.return_value = {"total_friends": 3}

    service = AnalyticsService(repository)

    assert service.get_analytics() == {"total_friends": 3}
