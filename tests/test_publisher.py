import json
from unittest.mock import patch
import pytest
from app.messaging.rabbitmq_publisher import RabbitMQPublisher


@pytest.fixture(autouse=True)
def configure_rabbitmq(monkeypatch):
    monkeypatch.setenv("RABBITMQ_PASSWORD", "test_password")

@patch("app.messaging.rabbitmq_publisher.pika.BlockingConnection")
def test_publish_event(mock_connection):
    channel = mock_connection.return_value.channel.return_value

    publisher = RabbitMQPublisher()
    publisher.publish({"event": "friends_updated"})

    channel.basic_publish.assert_called_once()

    arguments = channel.basic_publish.call_args.kwargs

    assert arguments["routing_key"] == "analytics_jobs"
    assert json.loads(arguments["body"]) == {
        "event": "friends_updated"
    }


@patch("app.messaging.rabbitmq_publisher.pika.BlockingConnection")
def test_queue_is_durable(mock_connection):
    channel = mock_connection.return_value.channel.return_value

    publisher = RabbitMQPublisher()
    publisher.publish({"event": "friends_updated"})

    channel.queue_declare.assert_called_once_with(
        queue="analytics_jobs",
        durable=True
    )


@patch("app.messaging.rabbitmq_publisher.pika.BlockingConnection")
def test_connection_is_closed(mock_connection):
    publisher = RabbitMQPublisher()
    publisher.publish({"event": "friends_updated"})

    mock_connection.return_value.close.assert_called_once()
