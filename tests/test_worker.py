
from unittest.mock import Mock, patch

from worker.main import run_worker


@patch("worker.main.pika.BlockingConnection")
def test_worker_configuration(mock_connection):
    consumer = Mock()
    parameters = Mock()

    channel = mock_connection.return_value.channel.return_value

    run_worker(consumer, parameters)

    channel.queue_declare.assert_called_once_with(
        queue="analytics_jobs",
        durable=True
    )

    channel.basic_qos.assert_called_once_with(
        prefetch_count=1
    )

    channel.basic_consume.assert_called_once_with(
        queue="analytics_jobs",
        on_message_callback=consumer.process_message,
        auto_ack=False
    )

    channel.start_consuming.assert_called_once()


@patch("worker.main.pika.BlockingConnection")
def test_worker_closes_connection(mock_connection):
    consumer = Mock()
    parameters = Mock()

    connection = mock_connection.return_value
    connection.is_open = True

    run_worker(consumer, parameters)

    connection.close.assert_called_once()
