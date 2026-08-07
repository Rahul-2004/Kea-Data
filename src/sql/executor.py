"""Small read-only PostgreSQL execution boundary for the interactive CLI."""

from __future__ import annotations

from typing import Any

import psycopg
from psycopg.rows import dict_row
from pydantic import BaseModel
from sql.sql_generator import SQLCandidate
from sql.sql_validator import SQLValidationResult, ContractValidationResult


class ExecutionResult(BaseModel):
    executed: bool
    blocked: bool
    blocked_reason: str | None = None
    database_error: str | None = None
    rows: list[dict[str, Any]] = []
    columns: list[str] = []


def execute_read_only(
    database_url: str,
    candidate: SQLCandidate,
    validation: SQLValidationResult,
    contract_validation: ContractValidationResult,
    *,
    statement_timeout_ms: int,
    max_result_rows: int,
) -> ExecutionResult:
    """Execute one generated statement in a transaction PostgreSQL cannot mutate.

    Enforces that only fully validated SQL may reach the database.
    """
    if candidate.status == "unresolved":
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason=f"Unresolved schema concept: {candidate.unresolved_reason}"
        )

    if not candidate.sql:
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason="No SQL provided"
        )

    if not validation.parsed:
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason="SQL could not be parsed"
        )

    if not validation.safe:
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason="SQL failed safety validation"
        )

    if not validation.schema_valid:
        error_msg = validation.errors[0] if validation.errors else "Unknown schema validity issue"
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason=error_msg
        )

    if not validation.relationship_valid:
        error_msg = [e for e in validation.errors if "join" in e.lower() or "missing on" in e.lower()]
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason=error_msg[0] if error_msg else "SQL used unauthorized joins"
        )

    if not contract_validation.valid:
        error_msg = contract_validation.errors[0] if contract_validation.errors else "SQL failed semantic contract validation"
        return ExecutionResult(
            executed=False,
            blocked=True,
            blocked_reason=error_msg
        )

    if max_result_rows < 1:
        raise ValueError("max_result_rows must be at least one.")
    if statement_timeout_ms < 1:
        raise ValueError("statement_timeout_ms must be at least one.")

    options = f"-c default_transaction_read_only=on -c statement_timeout={statement_timeout_ms}"
    
    rows = []
    columns = []
    try:
        with psycopg.connect(database_url, row_factory=dict_row, options=options) as connection:
            with connection.cursor() as cursor:
                cursor.execute(candidate.sql)
                if cursor.description is None:
                    return ExecutionResult(
                        executed=False,
                        blocked=True,
                        blocked_reason="Generated SQL did not return a result set."
                    )
                columns = [desc.name for desc in cursor.description]
                fetched = cursor.fetchmany(max_result_rows + 1)
                rows = [dict(row) for row in fetched][:max_result_rows]
                
        return ExecutionResult(
            executed=True,
            blocked=False,
            rows=rows,
            columns=columns
        )
    except Exception as e:
        return ExecutionResult(
            executed=False,
            blocked=False,
            database_error=str(e)
        )
