
from unittest.mock import Mock

from worker.consumer import AnalyticsConsumer


def test_successful_job():
    repository = Mock()
    repository.get_all.return_value = []

    analytics = Mock()
    analytics.calculate.return_value = {"total_friends": 0}

    storage = Mock()

    consumer = AnalyticsConsumer(
        repository, analytics, storage
    )

    channel = Mock()
    method = Mock(delivery_tag=1)

    consumer.process_message(
        channel,
        method,
        None,
        b'{"event": "friends_updated"}'
    )

    repository.get_all.assert_called_once()
    analytics.calculate.assert_called_once_with([])
    storage.save.assert_called_once_with(
        {"total_friends": 0}
    )

    channel.basic_ack.assert_called_once_with(
        delivery_tag=1
    )


def test_failed_job():
    repository = Mock()
    repository.get_all.side_effect = RuntimeError(
        "Database unavailable"
    )

    consumer = AnalyticsConsumer(
        repository, Mock(), Mock()
    )

    channel = Mock()
    method = Mock(delivery_tag=1)

    consumer.process_message(
        channel,
        method,
        None,
        b'{"event": "friends_updated"}'
    )

    channel.basic_ack.assert_not_called()

    channel.basic_nack.assert_called_once_with(
        delivery_tag=1,
        requeue=True
    )


def test_invalid_message():
    consumer = AnalyticsConsumer(
        Mock(), Mock(), Mock()
    )

    channel = Mock()
    method = Mock(delivery_tag=1)

    consumer.process_message(
        channel, method, None, b'invalid json'
    )

    channel.basic_nack.assert_called_once_with(
        delivery_tag=1,
        requeue=False
    )

def test_worker_invalidates_cache():
    repository = Mock()
    repository.get_all.return_value = []

    analytics = Mock()
    analytics.calculate.return_value = {"total_friends": 0}

    storage = Mock()
    cache = Mock()

    consumer = AnalyticsConsumer(
        repository, analytics, storage, cache=cache
    )

    consumer.process_message(
        Mock(),
        Mock(delivery_tag=1),
        None,
        b'{"event": "friends_updated"}'
    )

    cache.delete.assert_called_once_with("analytics")