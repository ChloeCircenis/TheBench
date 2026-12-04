from abc import ABC, abstractmethod

import psycopg
from psycopg.types.json import Jsonb


class AnalyticsRepository(ABC):

    @abstractmethod
    def save(self, results: dict):
        pass

    @abstractmethod
    def get(self):
        pass


class PostgresAnalyticsRepository(AnalyticsRepository):

    def __init__(self, config):
        self._config = config

    def save(self, results):
        with psycopg.connect(**self._config) as conn:
            conn.execute("""
                INSERT INTO analytics_results (id, results)
                VALUES (1, %s)
                ON CONFLICT (id)
                DO UPDATE SET
                    results = EXCLUDED.results,
                    updated_at = NOW()
            """, (Jsonb(results),))

    def get(self):
        with psycopg.connect(**self._config) as conn:
            row = conn.execute("""
                SELECT results
                FROM analytics_results
                WHERE id = 1
            """).fetchone()

        return row[0] if row else None
