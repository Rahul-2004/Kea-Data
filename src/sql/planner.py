"""LLM-backed structured planning with one bounded validation repair attempt."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Protocol

try:
    from mistralai.client import Mistral
except ImportError:
    Mistral = Any

from pydantic import BaseModel, ValidationError

from sql.context import SchemaContext
from sql.plan_models import LogicalPlan, PlanValidationResult
from sql.plan_validator import LogicalPlanValidator


class PlanProvider(Protocol):
    def generate(self, question: str, context: SchemaContext, errors: list[str] | None = None) -> str: ...


class MistralPlanProvider:
    """Produces JSON plans only; it is deliberately not an SQL generator."""

    SYSTEM_PROMPT = """You are a database logical-planning system. Return only a JSON object matching the supplied JSON schema. Do not output SQL. Use only provided tables, columns, foreign keys, and categorical samples. Include every table needed for a valid declared-FK join path."""

    def __init__(self, api_key: str, model: str, minimum_interval_seconds: float = 0.5, max_retries: int = 4):
        self.client = Mistral(api_key=api_key)
        self.model = model
        self.minimum_interval_seconds = minimum_interval_seconds
        self.max_retries = max_retries
        self._last_request_at = 0.0

    def generate(self, question: str, context: SchemaContext, errors: list[str] | None = None) -> str:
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
                return content
            except Exception as exc:
                self._last_request_at = time.monotonic()
                retryable = "429" in str(exc) or "rate_limit" in str(exc).lower()
                if not retryable or attempt == self.max_retries:
                    raise
                time.sleep(max(1.0, self.minimum_interval_seconds) * (2 ** attempt))
        raise RuntimeError("Planner retry loop ended unexpectedly.")


class PlannerArtifact(BaseModel):
    raw_response: str
    parsed_plan: LogicalPlan | None = None
    parse_error: str | None = None
    validation: PlanValidationResult | None = None
    repair_attempted: bool = False
    original_raw_response: str | None = None


def resolve_generator_mode(artifact: PlannerArtifact) -> str:
    if artifact.parsed_plan is None: return "parse_failure_recovery"
    if artifact.validation is not None:
        if artifact.validation.semantic_fatal_errors:
            return "blocked_semantic_fatal"
        if not artifact.validation.valid:
            return "invalid_plan_recovery"
    return "valid_plan"


class LogicalPlanner:
    def __init__(self, provider: PlanProvider, validator: LogicalPlanValidator | None = None):
        self.provider = provider
        self.validator = validator or LogicalPlanValidator()

    def plan(self, question: str, context: SchemaContext) -> PlannerArtifact:
        raw_response = ""
        try:
            raw_response = self.provider.generate(question, context)
            parsed = json.loads(raw_response)
            plan = LogicalPlan.model_validate(parsed)
            
            from sql.fanout import FanoutAnalyzer
            FanoutAnalyzer().analyze(plan, context)
            
            validation = self.validator.validate(plan, context)
            if validation.valid:
                return PlannerArtifact(
                    raw_response=raw_response, parsed_plan=plan, validation=validation, repair_attempted=False
                )
            repair_errors = validation.errors
        except Exception as exc:
            if isinstance(exc, ValidationError):
                repair_errors = [f"Plan JSON validation error: {error['msg']}" for error in exc.errors()]
            elif isinstance(exc, json.JSONDecodeError):
                repair_errors = [f"Plan JSON parsing error: {exc}"]
            else:
                return PlannerArtifact(raw_response=raw_response, parse_error=str(exc), repair_attempted=False)
        
        raw_repair_response = ""
        try:
            raw_repair_response = self.provider.generate(question, context, repair_errors)
            parsed_repair = json.loads(raw_repair_response)
            repaired = LogicalPlan.model_validate(parsed_repair)
            
            from sql.fanout import FanoutAnalyzer
            FanoutAnalyzer().analyze(repaired, context)
            
            return PlannerArtifact(
                raw_response=raw_repair_response,
                parsed_plan=repaired,
                validation=self.validator.validate(repaired, context),
                repair_attempted=True,
                original_raw_response=raw_response,
            )
        except Exception as exc:
            return PlannerArtifact(
                raw_response=raw_repair_response,
                parse_error=str(exc),
                repair_attempted=True,
                original_raw_response=raw_response,
            )