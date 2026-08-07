"""Typed, SQL-free representation of a question's logical query plan."""

from __future__ import annotations

from typing import Any, Literal
from enum import Enum

def normalize_table(table: str) -> str:
    return ".".join(table.split(".")[-2:])


from pydantic import BaseModel, Field, model_validator
from semantic.models import GrainRef

class JoinCardinality(str, Enum):
    ONE_TO_ONE = "1:1"
    ONE_TO_MANY = "1:N"
    MANY_TO_ONE = "N:1"
    MANY_TO_MANY = "N:M"
    UNKNOWN = "unknown"

class FanoutAction(str, Enum):
    PRESERVE = "preserve"
    REDUCE = "reduce"
    REJECT = "reject"

class ReductionStrategy(str, Enum):
    EXISTS = "exists"
    SEMI_JOIN = "semi_join"
    PRE_AGGREGATE = "pre_aggregate"
    DEDUPLICATE_BY_KEY = "deduplicate_by_key"
    LATEST_BY_TIMESTAMP = "latest_by_timestamp"

class FanoutDecision(BaseModel):
    metric_id: str | None
    source_grain: GrainRef
    edge_source_table: str
    edge_target_table: str
    cardinality: JoinCardinality
    action: FanoutAction
    target_grain: GrainRef | None = None
    reduction_strategy: str | None = None
    reason: str


class ColumnRef(BaseModel):
    table: str = Field(min_length=1, description="Fully qualified table id: database.schema.table")
    column: str = Field(min_length=1)
    concept: str | None = None
    source_phrase: str | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_table_name(cls, data: Any) -> Any:
        if isinstance(data, dict) and "table" in data:
            data["table"] = normalize_table(data["table"])
        return data

    @property
    def qualified_name(self) -> str:
        return f"{self.table}.{self.column}"


class JoinStep(BaseModel):
    source_table: str = Field(min_length=1)
    source_columns: list[str] = Field(min_length=1)
    target_table: str = Field(min_length=1)
    target_columns: list[str] = Field(min_length=1)
    relationship: Literal["one_to_one", "one_to_many", "many_to_one", "many_to_many"] | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_tables(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "source_table" in data:
                data["source_table"] = normalize_table(data["source_table"])
            if "target_table" in data:
                data["target_table"] = normalize_table(data["target_table"])
        return data

    @model_validator(mode="after")
    def matching_key_arity(self) -> "JoinStep":
        if len(self.source_columns) != len(self.target_columns):
            raise ValueError("Join source_columns and target_columns must have the same length.")
        return self


class SelectedField(BaseModel):
    name: str = Field(min_length=1)
    kind: Literal["column", "aggregate", "derived"]
    column: ColumnRef | None = None
    description: str = ""


class ColumnComparison(BaseModel):
    left: ColumnRef
    operator: Literal["=", "!=", "<", "<=", ">", ">="]
    right: ColumnRef

class PopulationDefinition(BaseModel):
    entity_concept: str
    conditions: list[Any] = Field(default_factory=list)

class FilterCondition(BaseModel):
    concept: str | None = None
    source_phrase: str | None = None
    column: ColumnRef
    operator: Literal["=", "!=", "<>", ">", ">=", "<", "<=", "in", "not_in", "is_null", "is_not_null", "between"]
    values: list[Any] = Field(default_factory=list)

    @model_validator(mode="after")
    def require_concept_for_ambiguous(self) -> "FilterCondition":
        if self.column and self.column.column == "status" and not self.concept:
            raise ValueError(f"Ambiguous column '{self.column.column}' requires a semantic concept.")
        return self


class PaymentAttemptPolicy(BaseModel):
    concept: str
    policy: Literal["has_successful_payment", "has_any_failed_attempt", "has_no_successful_payment", "latest_attempt_failed", "latest_attempt_succeeded"]
    table: str
    order_key: str
    status_column: str
    status_values: list[Any]

    @model_validator(mode="before")
    @classmethod
    def normalize_table_name(cls, data: Any) -> Any:
        if isinstance(data, dict) and "table" in data:
            data["table"] = normalize_table(data["table"])
        return data


class DateCondition(BaseModel):
    column: ColumnRef
    operation: Literal["between", "relative_period", "bucket", "date_difference"]
    unit: Literal["day", "week", "month", "quarter", "year", "academic_term"] | None = None
    start: str | None = None
    end: str | None = None
    description: str = ""


class Aggregation(BaseModel):
    output_name: str = Field(min_length=1)
    function: Literal["count", "sum", "avg", "min", "max"]
    column: ColumnRef | None = None
    distinct: bool = False
    grain: str | None = None
    input_grain: GrainRef | None = None
    grouping_grain: GrainRef | None = None
    fanout_decisions: list[FanoutDecision] = Field(default_factory=list)


class CalculationNode(BaseModel):
    operator: Literal["+", "-", "*", "/", "ratio", "percentage", "custom"]
    left: str | CalculationNode | None = None
    right: str | CalculationNode | None = None
    operand: str | None = None

class DerivedCalculation(BaseModel):
    output_name: str = Field(min_length=1)
    kind: Literal["ratio", "difference", "percentage", "custom", "expression"] = "expression"
    numerator: str | None = None
    denominator: str | None = None
    expression: CalculationNode | None = None
    dependencies: list[str] = Field(default_factory=list)
    description: str = Field(min_length=1)
    semantic_unit: str | None = None
    metric_identity: str | None = None
    eligible_population: PopulationDefinition | None = None
    numerator_population: PopulationDefinition | None = None
    denominator_population: PopulationDefinition | None = None


class HavingCondition(BaseModel):
    metric: str = Field(min_length=1, description="Aggregation or derived output name")
    operator: Literal["=", "!=", ">", ">=", "<", "<=", "between"]
    values: list[Any] = Field(default_factory=list)


class OrderBy(BaseModel):
    field: str = Field(min_length=1)
    direction: Literal["asc", "desc"] = "asc"


class CteRequirement(BaseModel):
    name: str = Field(min_length=1)
    purpose: str = Field(min_length=1)


class LogicalPlan(BaseModel):
    """A model-readable reasoning artifact. It cannot contain SQL."""

    @model_validator(mode="before")
    @classmethod
    def normalize_required_tables(cls, data: Any) -> Any:
        if isinstance(data, dict) and "required_tables" in data:
            data["required_tables"] = [normalize_table(t) for t in data["required_tables"]]
        return data

    dataset: str = Field(min_length=1)
    required_tables: list[str] = Field(min_length=1)
    join_path: list[JoinStep] = Field(default_factory=list)
    selected_fields: list[SelectedField] = Field(default_factory=list)
    filters: list[FilterCondition] = Field(default_factory=list)
    column_comparisons: list[ColumnComparison] = Field(default_factory=list)
    date_conditions: list[DateCondition] = Field(default_factory=list)
    aggregations: list[Aggregation] = Field(default_factory=list)
    group_by: list[ColumnRef] = Field(default_factory=list)
    derived_calculations: list[DerivedCalculation] = Field(default_factory=list)
    having: list[HavingCondition] = Field(default_factory=list)
    order_by: list[OrderBy] = Field(default_factory=list)
    limit: int | None = Field(default=None, ge=1, le=10000)
    distinct: bool = False
    ctes: list[CteRequirement] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    payment_policies: list[PaymentAttemptPolicy] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_tables_and_outputs(self) -> "LogicalPlan":
        if len(set(self.required_tables)) != len(self.required_tables):
            raise ValueError("required_tables must not contain duplicates.")
        selected_names = [field.name for field in self.selected_fields]
        aggregation_names = [aggregation.output_name for aggregation in self.aggregations]
        derived_names = [calculation.output_name for calculation in self.derived_calculations]
        if len(set(selected_names)) != len(selected_names) or len(set(aggregation_names)) != len(aggregation_names) or len(set(derived_names)) != len(derived_names):
            raise ValueError("Output names must be unique within selected fields, aggregations, and derived calculations.")
        aggregate_projections = {field.name for field in self.selected_fields if field.kind == "aggregate"}
        derived_projections = {field.name for field in self.selected_fields if field.kind == "derived"}
        
        # 1. Selected column names cannot overlap with aggregations or derived names.
        selected_columns = set(selected_names) - aggregate_projections - derived_projections
        overlap_selected_agg = selected_columns & set(aggregation_names)
        overlap_selected_der = selected_columns & set(derived_names)
        
        # 2. Aggregations and derived names cannot overlap with each other.
        overlap_agg_der = set(aggregation_names) & set(derived_names)
        
        # 3. An aggregate selected field can't be mapped to a derived calculation, and vice-versa
        overlap_agg_proj_der = aggregate_projections & set(derived_names)
        overlap_der_proj_agg = derived_projections & set(aggregation_names)
        
        forbidden_overlap = overlap_selected_agg | overlap_selected_der | overlap_agg_der | overlap_agg_proj_der | overlap_der_proj_agg
        
        if forbidden_overlap:
            raise ValueError("Output name overlap detected. Check that aggregate/derived projections map to the correct computation types and that column names do not conflict.")
        return self

    def referenced_columns(self) -> list[ColumnRef]:
        columns = [field.column for field in self.selected_fields if field.column]
        columns.extend(filter_.column for filter_ in self.filters)
        for comp in self.column_comparisons:
            columns.extend([comp.left, comp.right])
        columns.extend(condition.column for condition in self.date_conditions)
        columns.extend(aggregation.column for aggregation in self.aggregations if aggregation.column)
        columns.extend(self.group_by)
        return columns

    def output_names(self) -> set[str]:
        return {
            *(field.name for field in self.selected_fields),
            *(aggregation.output_name for aggregation in self.aggregations),
            *(calculation.output_name for calculation in self.derived_calculations),
        }


class PlanValidationResult(BaseModel):
    valid: bool
    errors: list[str] = Field(default_factory=list)
    semantic_fatal_errors: list[str] = Field(default_factory=list)
    recoverable_errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
