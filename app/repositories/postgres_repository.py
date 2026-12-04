
import psycopg
from psycopg.rows import dict_row

from app.models.friend import Friend
from app.repositories.friend_repository import FriendRepository


class PostgresFriendRepository(FriendRepository):

    def __init__(self, config):
        self._config = config

    def _connect(self):
        return psycopg.connect(
            **self._config,
            row_factory=dict_row
        )

    def _values(self, friend):
        return (
            friend.nickname,
            friend.emotional_support,
            friend.trust,
            friend.reliability,
            friend.reciprocity,
            friend.quality_time,
        )

    def save(self, friend):
        try:
            with self._connect() as conn:
                conn.execute("""
                    INSERT INTO friends (
                        nickname,
                        emotional_support,
                        trust,
                        reliability,
                        reciprocity,
                        quality_time
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, self._values(friend))

        except psycopg.errors.UniqueViolation as error:
            raise ValueError("Nickname already exists.") from error

    def get(self, nickname):
        with self._connect() as conn:
            row = conn.execute("""
                SELECT nickname, emotional_support,
                       trust, reliability, reciprocity,
                       quality_time
                FROM friends
                WHERE nickname = %s
            """, (nickname,)).fetchone()

        return Friend(**row) if row else None

    def get_all(self):
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT nickname, emotional_support,
                       trust, reliability, reciprocity,
                       quality_time
                FROM friends
                ORDER BY id
            """).fetchall()

        return [Friend(**row) for row in rows]

    def delete(self, nickname):
        with self._connect() as conn:
            conn.execute("""
                DELETE FROM friends
                WHERE nickname = %s
            """, (nickname,))

    def replace(self, nickname, friend):
        try:
            with self._connect() as conn:
                result = conn.execute("""
                    UPDATE friends
                    SET nickname = %s,
                        emotional_support = %s,
                        trust = %s,
                        reliability = %s,
                        reciprocity = %s,
                        quality_time = %s
                    WHERE nickname = %s
                """, self._values(friend) + (nickname,))

                if result.rowcount == 0:
                    raise ValueError("Friend does not exist.")

        except psycopg.errors.UniqueViolation as error:
            raise ValueError("Nickname already exists.") from error
