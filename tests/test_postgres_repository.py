
import os
import pytest
import psycopg

from dotenv import load_dotenv
from app.repositories.postgres_repository import PostgresFriendRepository

from tests.test_friend_repository import (
    friend,
    test_save_friend,
    test_get_nonexistent_friend,
    test_get_all_friends,
    test_delete_friend,
    test_replace_friend,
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
        conn.execute("TRUNCATE TABLE friends RESTART IDENTITY")

    yield PostgresFriendRepository(config)

    with psycopg.connect(**config) as conn:
        conn.execute("TRUNCATE TABLE friends RESTART IDENTITY")

def test_flask_postgres_integration(repository, friend):
    from app import create_app
    from dataclasses import asdict

    app = create_app(repository=repository)
    client = app.test_client()

    response = client.post(
        "/api/friends",
        json=asdict(friend)
    )

    assert response.status_code == 201
    assert repository.get(friend.nickname) == friend

    # Create a new application instance
    new_app = create_app(repository=repository)
    new_client = new_app.test_client()

    response = new_client.get(
        f"/api/friends/{friend.nickname}"
    )

    assert response.status_code == 200
    assert response.get_json() == asdict(friend)
