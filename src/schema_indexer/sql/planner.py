"""LLM-backed structured planning with one bounded validation repair attempt."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Protocol

from mistralai.client import Mistral
from pydantic import ValidationError

from schema_indexer.sql.context import SchemaContext
from schema_indexer.sql.plan_models import LogicalPlan, PlanValidationResult
from schema_indexer.sql.plan_validator import LogicalPlanValidator


class PlanProvider(Protocol):
    def generate(self, question: str, context: SchemaContext, errors: list[str] | None = None) -> dict[str, Any]: ...


class MistralPlanProvider:
    """Produces JSON plans only; it is deliberately not an SQL generator."""

    SYSTEM_PROMPT = """You are a database logical-planning system. Return only a JSON object matching the supplied JSON schema. Do not output SQL. Use only provided tables, columns, foreign keys, and categorical samples. Include every table needed for a valid declared-FK join path."""

    def __init__(self, api_key: str, model: str, minimum_interval_seconds: float = 0.5, max_retries: int = 4):
        self.client = Mistral(api_key=api_key)
        self.model = model
        self.minimum_interval_seconds = minimum_interval_seconds
        self.max_retries = max_retries
        self._last_request_at = 0.0

    def generate(self, question: str, context: SchemaContext, errors: list[str] | None = None) -> dict[str, Any]:
        payload = {
            "question": question,
            "logical_plan_json_schema": LogicalPlan.model_json_schema(),
            "schema_context": context.to_planner_payload(),
            "repair_errors": errors or [],
        }
        for attempt in range(self.max_retries + 1):
            remaining = self.minimum_interval_seconds - (time.monotonic() - self._last_request_at)
            if remaining > 0:
                time.sleep(remaining)
            try:
                response = self.client.chat.complete(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": json.dumps(payload)},
                    ],
                    response_format={"type": "json_object"},
                )
                self._last_request_at = time.monotonic()
                content = response.choices[0].message.content
                if not content:
                    raise ValueError("Planner returned an empty response.")
                return json.loads(content)
            except Exception as exc:
                self._last_request_at = time.monotonic()
                retryable = "429" in str(exc) or "rate_limit" in str(exc).lower()
                if not retryable or attempt == self.max_retries:
                    raise
                time.sleep(max(1.0, self.minimum_interval_seconds) * (2 ** attempt))
        raise RuntimeError("Planner retry loop ended unexpectedly.")


@dataclass
class PlanAttempt:
    plan: LogicalPlan
    validation: PlanValidationResult
    repair_count: int


class LogicalPlanner:
    def __init__(self, provider: PlanProvider, validator: LogicalPlanValidator | None = None):
        self.provider = provider
        self.validator = validator or LogicalPlanValidator()

    def plan(self, question: str, context: SchemaContext) -> PlanAttempt:
        try:
            plan = LogicalPlan.model_validate(self.provider.generate(question, context))
            validation = self.validator.validate(plan, context)
            if validation.valid:
                return PlanAttempt(plan, validation, repair_count=0)
            repair_errors = validation.errors
        except ValidationError as exc:
            repair_errors = [f"Plan JSON validation error: {error['msg']}" for error in exc.errors()]
        repaired = LogicalPlan.model_validate(self.provider.generate(question, context, repair_errors))
        return PlanAttempt(repaired, self.validator.validate(repaired, context), repair_count=1)