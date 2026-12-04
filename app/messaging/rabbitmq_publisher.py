import json
import os
import pika

from app.messaging.publisher import MessagePublisher


class RabbitMQPublisher(MessagePublisher):

    def __init__(self):
        self._host = os.getenv("RABBITMQ_HOST", "localhost")
        self._port = int(os.getenv("RABBITMQ_PORT", "5672"))
        self._queue = "analytics_jobs"

    def publish(self, message: dict):

        credentials = pika.PlainCredentials(
            os.getenv("RABBITMQ_USER", "thebench_user"),
            os.environ["RABBITMQ_PASSWORD"]
        )

        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=self._host,
                port=self._port,
                credentials=credentials
            )
        )

        try:
            channel = connection.channel()

            channel.queue_declare(
                queue=self._queue,
                durable=True
            )

            channel.confirm_delivery()

            channel.basic_publish(
                exchange="",
                routing_key=self._queue,
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type="application/json"
                ),
                mandatory=True
            )

        finally:
            connection.close()
