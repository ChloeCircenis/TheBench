
import os
import pytest
import psycopg

from dotenv import load_dotenv
from app.repositories.analytics_repository import (
    PostgresAnalyticsRepository
)

load_dotenv()

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="PostgreSQL integration tests not enabled"
)


@pytest.fixture
def repository():
    config = {
        "host": "localhost",
        "port": 5432,
        "dbname": "thebench_test",
        "user": os.environ["POSTGRES_USER"],
        "password": os.environ["POSTGRES_PASSWORD"],
    }

    with psycopg.connect(**config) as conn:
        conn.execute("TRUNCATE TABLE analytics_results")

    yield PostgresAnalyticsRepository(config)

    with psycopg.connect(**config) as conn:
        conn.execute("TRUNCATE TABLE analytics_results")


def test_save_analytics(repository):
    results = {
        "total_friends": 3,
        "average_score": 4.2
    }

    repository.save(results)

    assert repository.get() == results


def test_no_analytics(repository):
    assert repository.get() is None


def test_update_analytics(repository):
    repository.save({"total_friends": 3})
    repository.save({"total_friends": 4})

    assert repository.get() == {"total_friends": 4}


def test_repeated_save(repository):
    results = {"total_friends": 3}

    repository.save(results)
    repository.save(results)

    assert repository.get() == results
