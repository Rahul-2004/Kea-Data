"""Fixed-prompt SQL generation from the retrieved schema package and logical plan.

This module deliberately does *not* validate, execute, or repair SQL.  Those
are separate pipeline stages so the evaluator can identify where a failure
occurred.  It always calls the generator, including for invalid or unparsed
plans, and records which recovery mode was used.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Literal, Protocol

from mistralai.client import Mistral
from pydantic import BaseModel, Field, field_validator

from schema_indexer.sql.context import SchemaContext
from schema_indexer.sql.plan_models import LogicalPlan, PlanValidationResult


GeneratorMode = Literal["valid_plan", "invalid_plan_recovery", "parse_failure_recovery"]


class SQLGenerationResult(BaseModel):
    """The generator's response before SQL safety and schema validation."""

    sql: str = Field(min_length=1)
    cited_tables: list[str] = Field(default_factory=list)
    cited_columns: list[str] = Field(default_factory=list)
    generator_mode: GeneratorMode

    @field_validator("sql")
    @classmethod
    def strip_sql(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("SQL must not be empty.")
        return value


class SQLGeneratorProvider(Protocol):
    def generate(self, rendered_prompt: str) -> dict[str, Any]: ...


class SQLPromptTemplate:
    """Renders the fixed SQL system prompt with the current question inputs."""

    _PLACEHOLDERS = (
        "{{QUESTION}}",
        "{{DATASET}}",
        "{{LOGICAL_PLAN}}",
        "{{PLAN_VALIDATION}}",
        "{{SCHEMA_CONTEXT}}",
    )

    def __init__(self, prompt_path: Path | None = None):
        self.prompt_path = prompt_path or Path(__file__).with_name("queryprompt.md")
        self.template = self.prompt_path.read_text(encoding="utf-8")
        missing = [placeholder for placeholder in self._PLACEHOLDERS if placeholder not in self.template]
        if missing:
            raise ValueError(f"SQL prompt is missing placeholders: {', '.join(missing)}")

    @staticmethod
    def sql_name(table_id: str) -> str:
        """Convert internal ``database.schema.table`` ids to ``schema.table``."""
        parts = table_id.split(".")
        if len(parts) < 2 or not all(parts):
            raise ValueError(f"Cannot derive executable sql_name from table id: {table_id!r}")
        return ".".join(parts[-2:])

    @classmethod
    def schema_payload(cls, context: SchemaContext) -> dict[str, Any]:
        payload = context.to_planner_payload()
        for table in payload["tables"]:
            table["sql_name"] = cls.sql_name(table["table_id"])
        for edge in payload["foreign_key_graph"]:
            edge["source_sql_name"] = cls.sql_name(edge["source_table"])
            edge["target_sql_name"] = cls.sql_name(edge["target_table"])
        return payload

    def render(
        self,
        *,
        question: str,
        dataset: str,
        logical_plan: dict[str, Any],
        plan_validation: dict[str, Any],
        schema_context: SchemaContext,
    ) -> str:
        replacements = {
            "{{QUESTION}}": question,
            "{{DATASET}}": dataset,
            "{{LOGICAL_PLAN}}": json.dumps(logical_plan, indent=2, ensure_ascii=False, default=str),
            "{{PLAN_VALIDATION}}": json.dumps(plan_validation, indent=2, ensure_ascii=False, default=str),
            "{{SCHEMA_CONTEXT}}": json.dumps(self.schema_payload(schema_context), indent=2, ensure_ascii=False),
        }
        rendered = self.template
        for placeholder, value in replacements.items():
            rendered = rendered.replace(placeholder, value)
        unresolved = [placeholder for placeholder in self._PLACEHOLDERS if placeholder in rendered]
        if unresolved:
            raise ValueError(f"SQL prompt has unresolved placeholders: {', '.join(unresolved)}")
        return rendered


class MistralSQLGeneratorProvider:
    """Mistral transport with bounded retry and rate-limit pacing."""

    def __init__(self, api_key: str, model: str, minimum_interval_seconds: float = 0.5, max_retries: int = 4):
        self.client = Mistral(api_key=api_key)
        self.model = model
        self.minimum_interval_seconds = minimum_interval_seconds
        self.max_retries = max_retries
        self._last_request_at = 0.0

    def generate(self, rendered_prompt: str) -> dict[str, Any]:
        for attempt in range(self.max_retries + 1):
            remaining = self.minimum_interval_seconds - (time.monotonic() - self._last_request_at)
            if remaining > 0:
                time.sleep(remaining)
            try:
                response = self.client.chat.complete(
                    model=self.model,
                    messages=[{"role": "system", "content": rendered_prompt}],
                    response_format={"type": "json_object"},
                )
                self._last_request_at = time.monotonic()
                content = response.choices[0].message.content
                if not content:
                    raise ValueError("SQL generator returned an empty response.")
                parsed = json.loads(content)
                if not isinstance(parsed, dict):
                    raise ValueError("SQL generator response was not a JSON object.")
                return parsed
            except Exception as exc:
                self._last_request_at = time.monotonic()
                retryable = "429" in str(exc) or "rate_limit" in str(exc).lower()
                if not retryable or attempt == self.max_retries:
                    raise
                time.sleep(max(1.0, self.minimum_interval_seconds) * (2**attempt))
        raise RuntimeError("SQL generator retry loop ended unexpectedly.")


class SQLGenerator:
    """Calls SQL generation for valid, invalid, and unparsed planning outcomes."""

    def __init__(self, provider: SQLGeneratorProvider, prompt: SQLPromptTemplate | None = None):
        self.provider = provider
        self.prompt = prompt or SQLPromptTemplate()

    @staticmethod
    def mode_for(plan: LogicalPlan | None, validation: PlanValidationResult | None) -> GeneratorMode:
        if plan is None:
            return "parse_failure_recovery"
        if validation is not None and validation.valid:
            return "valid_plan"
        return "invalid_plan_recovery"

    def generate(
        self,
        *,
        question: str,
        context: SchemaContext,
        plan: LogicalPlan | None,
        validation: PlanValidationResult | None,
        raw_planner_response: Any | None = None,
        planner_error: str | None = None,
    ) -> SQLGenerationResult:
        """Generate SQL without treating plan validity as a gate.

        An unparsed plan is represented explicitly, preserving raw planner
        output and its parse error so the SQL generator can make a bounded
        best effort from the question and authoritative schema package.
        """
        mode = self.mode_for(plan, validation)
        if plan is None:
            logical_plan: dict[str, Any] = {
                "status": "unparsed",
                "raw_planner_response": raw_planner_response,
                "planner_error": planner_error or "Logical plan could not be parsed.",
                "generator_mode": mode,
            }
        else:
            logical_plan = plan.model_dump(mode="json")
            logical_plan["generator_mode"] = mode

        validation_payload = (
            validation.model_dump(mode="json")
            if validation is not None
            else {"valid": False, "errors": [planner_error or "Logical plan could not be parsed."], "warnings": []}
        )
        rendered_prompt = self.prompt.render(
            question=question,
            dataset=context.dataset,
            logical_plan=logical_plan,
            plan_validation=validation_payload,
            schema_context=context,
        )
        raw_result = self.provider.generate(rendered_prompt)
        # Mode is pipeline metadata. Do not allow an LLM response to mislabel it.
        raw_result["generator_mode"] = mode
        return SQLGenerationResult.model_validate(raw_result)
