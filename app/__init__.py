
import os

from flask import Flask
from dotenv import load_dotenv

from app.services.friend_service import FriendService
from app.routes.friends import create_friend_blueprint
from app.repositories.memory_repository import InMemoryFriendRepository
from app.repositories.postgres_repository import PostgresFriendRepository
from app.routes.views import views
from app.observers.analytics_observer import AnalyticsObserver
from app.messaging.rabbitmq_publisher import RabbitMQPublisher
import redis

from app.caching.redis_cache import RedisCache
from app.repositories.analytics_repository import (
    PostgresAnalyticsRepository
)
from app.services.analytics_service import AnalyticsService
from app.routes.analytics import create_analytics_blueprint


def create_app(
    repository=None,
    publisher=None,
    analytics_repository=None,
    cache=None
):
    load_dotenv()

    app = Flask(__name__)

    if repository is None:
        if os.getenv("STORAGE_BACKEND", "memory") == "postgres":
            repository = PostgresFriendRepository({
                "host": os.getenv("POSTGRES_HOST", "localhost"),
                "port": int(os.getenv("POSTGRES_PORT", "5432")),
                "dbname": os.environ["POSTGRES_DB"],
                "user": os.environ["POSTGRES_USER"],
                "password": os.environ["POSTGRES_PASSWORD"],
            })
        else:
            repository = InMemoryFriendRepository()

    friend_service = FriendService(repository)

    if publisher is None:
        if (
            os.getenv("MESSAGING_ENABLED", "false").lower() == "true"
            and isinstance(repository, PostgresFriendRepository)
        ):
            publisher = RabbitMQPublisher()

    if publisher is not None:
        friend_service.attach(
            AnalyticsObserver(publisher)
        )

    app.register_blueprint(
        create_friend_blueprint(friend_service)
    )

    app.register_blueprint(views)


    if analytics_repository is None:
        if isinstance(repository, PostgresFriendRepository):
            analytics_repository = PostgresAnalyticsRepository({
                "host": os.getenv("POSTGRES_HOST", "localhost"),
                "port": int(os.getenv("POSTGRES_PORT", "5432")),
                "dbname": os.environ["POSTGRES_DB"],
                "user": os.environ["POSTGRES_USER"],
                "password": os.environ["POSTGRES_PASSWORD"],
            })

    if analytics_repository is not None:

        if (
            cache is None
            and isinstance(repository, PostgresFriendRepository)
            and os.getenv("CACHE_ENABLED", "false").lower() == "true"
        ):
            cache = RedisCache(
                redis.Redis(
                    host=os.getenv("REDIS_HOST", "localhost"),
                    port=int(os.getenv("REDIS_PORT", "6379")),
                    socket_connect_timeout=1,
                    socket_timeout=1
                )
            )

        analytics_service = AnalyticsService(
            analytics_repository,
            cache
        )

        app.register_blueprint(
            create_analytics_blueprint(analytics_service)
        )
    
    return app
