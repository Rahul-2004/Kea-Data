"""Small read-only PostgreSQL execution boundary for the interactive CLI."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import psycopg
from psycopg.rows import dict_row


@dataclass(frozen=True)
class QueryExecutionResult:
    rows: list[dict[str, Any]]
    truncated: bool


def execute_read_only(
    database_url: str,
    statement: str,
    *,
    statement_timeout_ms: int,
    max_result_rows: int,
) -> QueryExecutionResult:
    """Execute one generated statement in a transaction PostgreSQL cannot mutate.

    SQL safety/schema validation remains a distinct pipeline stage. This is a
    defence-in-depth boundary for interactive use: PostgreSQL rejects writes in
    the session even if a generator returns an unsafe statement.
    """
    if max_result_rows < 1:
        raise ValueError("max_result_rows must be at least one.")
    if statement_timeout_ms < 1:
        raise ValueError("statement_timeout_ms must be at least one.")

    options = f"-c default_transaction_read_only=on -c statement_timeout={statement_timeout_ms}"
    with psycopg.connect(database_url, row_factory=dict_row, options=options) as connection:
        with connection.cursor() as cursor:
            cursor.execute(statement)
            if cursor.description is None:
                raise ValueError("Generated SQL did not return a result set.")
            rows = [dict(row) for row in cursor.fetchmany(max_result_rows + 1)]

    return QueryExecutionResult(rows=rows[:max_result_rows], truncated=len(rows) > max_result_rows)
