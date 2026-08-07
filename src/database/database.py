from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from psycopg import Connection
from psycopg.rows import dict_row

from core.config import Settings


class Database:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @contextmanager
    def connect(
        self,
        *,
        row_factory: Any = None,
    ) -> Iterator[Connection[Any]]:
        connection_kwargs: dict[str, Any] = {
            "connect_timeout": 5,
        }

        if row_factory is not None:
            connection_kwargs["row_factory"] = row_factory

        connection = psycopg.connect(
            self.settings.database_url,
            **connection_kwargs,
        )

        try:
            yield connection
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def ping(self) -> bool:
        with self.connect() as connection:
            row = connection.execute("SELECT 1").fetchone()
            return row is not None and row[0] == 1

    def list_tables(self) -> list[dict[str, str]]:
        query = """
            SELECT
                table_schema,
                table_name
            FROM information_schema.tables
            WHERE table_type = 'BASE TABLE'
              AND table_schema NOT IN (
                  'pg_catalog',
                  'information_schema'
              )
            ORDER BY table_schema, table_name
        """

        with self.connect(row_factory=dict_row) as connection:
            rows = connection.execute(query).fetchall()

        return [dict(row) for row in rows]

    def list_columns(
        self,
        schema_name: str,
        table_name: str,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                column_name,
                data_type,
                is_nullable,
                column_default,
                ordinal_position
            FROM information_schema.columns
            WHERE table_schema = %s
              AND table_name = %s
            ORDER BY ordinal_position
        """

        with self.connect(row_factory=dict_row) as connection:
            rows = connection.execute(
                query,
                (schema_name, table_name),
            ).fetchall()

        return [dict(row) for row in rows]

    def get_constraints(
        self,
        schema_name: str,
        table_name: str,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                c.conname AS constraint_name,
                c.contype AS constraint_type,
                a.attname AS column_name,
                foreign_table.relname AS target_table,
                foreign_attribute.attname AS target_column
            FROM pg_constraint c
            JOIN pg_class t ON c.conrelid = t.oid
            JOIN pg_namespace n ON t.relnamespace = n.oid
            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = ANY(c.conkey)
            LEFT JOIN pg_class foreign_table ON c.confrelid = foreign_table.oid
            LEFT JOIN pg_attribute foreign_attribute ON foreign_attribute.attrelid = foreign_table.oid AND foreign_attribute.attnum = ANY(c.confkey)
            WHERE n.nspname = %s
              AND t.relname = %s
              AND c.contype IN ('p', 'f');
        """
        with self.connect(row_factory=dict_row) as connection:
            rows = connection.execute(
                query,
                (schema_name, table_name),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_comments(
        self,
        schema_name: str,
        table_name: str,
    ) -> dict[str, Any]:
        table_query = """
            SELECT obj_description(pg_class.oid, 'pg_class') AS table_comment
            FROM pg_class
            JOIN pg_namespace ON pg_namespace.oid = pg_class.relnamespace
            WHERE pg_namespace.nspname = %s 
              AND pg_class.relname = %s;
        """
        
        column_query = """
            SELECT 
                a.attname AS column_name,
                col_description(a.attrelid, a.attnum) AS column_comment
            FROM pg_attribute a
            JOIN pg_class t ON a.attrelid = t.oid
            JOIN pg_namespace n ON t.relnamespace = n.oid
            WHERE n.nspname = %s 
              AND t.relname = %s
              AND a.attnum > 0 
              AND NOT a.attisdropped;
        """
        
        with self.connect(row_factory=dict_row) as connection:
            table_rows = connection.execute(table_query, (schema_name, table_name)).fetchall()
            col_rows = connection.execute(column_query, (schema_name, table_name)).fetchall()
            
        return {
            "table_comment": table_rows[0]["table_comment"] if table_rows and table_rows[0]["table_comment"] else None,
            "column_comments": {row["column_name"]: row["column_comment"] for row in col_rows if row["column_comment"]}
        }