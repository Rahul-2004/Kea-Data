from __future__ import annotations

import unittest
from unittest.mock import patch

from schema_indexer.sql.executor import execute_read_only


class _Cursor:
    description = ("result",)

    def __init__(self) -> None:
        self.statement: str | None = None

    def execute(self, statement: str) -> None:
        self.statement = statement

    def fetchmany(self, size: int) -> list[dict[str, int]]:
        self.size = size
        return [{"result": 1}, {"result": 2}, {"result": 3}]

    def __enter__(self) -> "_Cursor":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class _Connection:
    def __init__(self) -> None:
        self.cursor_instance = _Cursor()

    def cursor(self) -> _Cursor:
        return self.cursor_instance

    def __enter__(self) -> "_Connection":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class SQLExecutorTests(unittest.TestCase):
    def test_uses_a_read_only_session_and_truncates_display_rows(self) -> None:
        connection = _Connection()
        with patch("schema_indexer.sql.executor.psycopg.connect", return_value=connection) as connect:
            result = execute_read_only(
                "postgresql://reader@localhost:5432/kea_data",
                "SELECT 1 AS result",
                statement_timeout_ms=5000,
                max_result_rows=2,
            )

        self.assertEqual(result.rows, [{"result": 1}, {"result": 2}])
        self.assertTrue(result.truncated)
        self.assertEqual(connection.cursor_instance.statement, "SELECT 1 AS result")
        self.assertEqual(connection.cursor_instance.size, 3)
        self.assertIn("default_transaction_read_only=on", connect.call_args.kwargs["options"])
        self.assertIn("statement_timeout=5000", connect.call_args.kwargs["options"])


if __name__ == "__main__":
    unittest.main()
