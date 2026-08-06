"""Typed, SQL-free representation of a question's logical query plan."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class ColumnRef(BaseModel):
    table: str = Field(min_length=1, description="Fully qualified table id: database.schema.table")
    column: str = Field(min_length=1)

    @property
    def qualified_name(self) -> str:
        return f"{self.table}.{self.column}"


class JoinStep(BaseModel):
    source_table: str = Field(min_length=1)
    source_columns: list[str] = Field(min_length=1)
    target_table: str = Field(min_length=1)
    target_columns: list[str] = Field(min_length=1)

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


class FilterCondition(BaseModel):
    column: ColumnRef
    operator: Literal["=", "!=", "<>", ">", ">=", "<", "<=", "in", "not_in", "is_null", "is_not_null", "between"]
    values: list[Any] = Field(default_factory=list)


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


class DerivedCalculation(BaseModel):
    output_name: str = Field(min_length=1)
    kind: Literal["ratio", "difference", "percentage", "custom"]
    numerator: str | None = None
    denominator: str | None = None
    description: str = Field(min_length=1)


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

    dataset: str = Field(min_length=1)
    required_tables: list[str] = Field(min_length=1)
    join_path: list[JoinStep] = Field(default_factory=list)
    selected_fields: list[SelectedField] = Field(default_factory=list)
    filters: list[FilterCondition] = Field(default_factory=list)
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
        forbidden_overlap = (
            ((set(selected_names) - aggregate_projections) & set(aggregation_names)) |
            ((set(selected_names) - derived_projections) & set(derived_names)) |
            (set(derived_names) & set(aggregation_names))
        )
        if forbidden_overlap:
            raise ValueError("Only an aggregate or derived selected field may repeat its matching output name, and aggregations/derivations must not overlap.")
        return self

    def referenced_columns(self) -> list[ColumnRef]:
        columns = [field.column for field in self.selected_fields if field.column]
        columns.extend(filter_.column for filter_ in self.filters)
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
    warnings: list[str] = Field(default_factory=list)
