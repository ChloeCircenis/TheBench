
import os
import logging

import pika
from dotenv import load_dotenv

from app.repositories.postgres_repository import (
    PostgresFriendRepository
)
from app.repositories.analytics_repository import (
    PostgresAnalyticsRepository
)
from worker.analytics import FriendshipAnalytics
from worker.consumer import AnalyticsConsumer
import redis
from app.caching.redis_cache import RedisCache


logger = logging.getLogger(__name__)


def run_worker(consumer, parameters):
    connection = pika.BlockingConnection(parameters)

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue="analytics_jobs",
            durable=True
        )

        channel.basic_qos(prefetch_count=1)

        channel.basic_consume(
            queue="analytics_jobs",
            on_message_callback=consumer.process_message,
            auto_ack=False
        )

        logger.info("Worker waiting for analytics jobs...")

        channel.start_consuming()

    except KeyboardInterrupt:
        logger.info("Stopping analytics worker...")

    finally:
        if connection.is_open:
            connection.close()


def main():
    load_dotenv()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )

    database_config = {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.environ["POSTGRES_DB"],
        "user": os.environ["POSTGRES_USER"],
        "password": os.environ["POSTGRES_PASSWORD"],
    }

    repository = PostgresFriendRepository(database_config)
    storage = PostgresAnalyticsRepository(database_config)
    analytics = FriendshipAnalytics()

    cache = None

    if os.getenv("CACHE_ENABLED", "false").lower() == "true":
        cache = RedisCache(
            redis.Redis(
                host=os.getenv("REDIS_HOST", "localhost"),
                port=int(os.getenv("REDIS_PORT", "6379")),
                socket_connect_timeout=1,
                socket_timeout=1
            )
        )

    consumer = AnalyticsConsumer(
        repository,
        analytics,
        storage,
        cache=cache
    )

    credentials = pika.PlainCredentials(
        os.environ["RABBITMQ_USER"],
        os.environ["RABBITMQ_PASSWORD"]
    )

    parameters = pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        port=int(os.getenv("RABBITMQ_PORT", "5672")),
        credentials=credentials
    )

    run_worker(consumer, parameters)


if __name__ == "__main__":
    main()
