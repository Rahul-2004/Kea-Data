"""Logical planning contracts and validation; SQL generation is intentionally absent."""

from schema_indexer.sql.context import SchemaContext, SchemaContextBuilder
from schema_indexer.sql.plan_models import LogicalPlan, PlanValidationResult
from schema_indexer.sql.plan_validator import LogicalPlanValidator
from schema_indexer.sql.planner import LogicalPlanner, PlanAttempt

__all__ = [
    "LogicalPlan",
    "LogicalPlanValidator",
    "LogicalPlanner",
    "PlanAttempt",
    "PlanValidationResult",
    "SchemaContext",
    "SchemaContextBuilder",
]
