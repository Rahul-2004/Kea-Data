"""Read-only categorical samples for planner grounding.

Samples are evidence, not a complete domain enumeration, so the validator
reports unknown values as warnings rather than incorrectly rejecting them.
"""

from __future__ import annotations

from functools import lru_cache

import psycopg
from psycopg import sql


TEXTUAL_TYPES = {"text", "character varying", "character", "boolean"}


class PostgresSampleValueProvider:
    def __init__(self, database_url: str, limit: int = 12):
        self.database_url = database_url
        self.limit = limit

    @lru_cache(maxsize=512)
    def values_for(self, table_id: str, column: str, data_type: str) -> list[str]:
        if data_type not in TEXTUAL_TYPES:
            return []
        _, schema_name, table_name = table_id.split(".", maxsplit=2)
        statement = sql.SQL(
            "SELECT DISTINCT {column}::text FROM {schema}.{table} "
            "WHERE {column} IS NOT NULL ORDER BY 1 LIMIT %s"
        ).format(
            schema=sql.Identifier(schema_name),
            table=sql.Identifier(table_name),
            column=sql.Identifier(column),
        )
        # The SQL is identifier-quoted from persisted metadata and the session is
        # read-only, so this provider cannot mutate the database.
        with psycopg.connect(self.database_url, options="-c default_transaction_read_only=on") as connection:
            rows = connection.execute(statement, (self.limit,)).fetchall()
        return [str(row[0]) for row in rows]
