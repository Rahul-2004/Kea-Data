"""Build the exact schema package supplied to the logical planner."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Protocol, Any
from pydantic import BaseModel, Field, model_validator

from retrieval.retrieval import ForeignKeyEdge, RetrievalResult

SEMANTIC_CONCEPTS = {
    "order_status": ["retail.sales_orders.status"],
    "payment_status": ["retail.payments.status"],
    "return_status": ["retail.returns.status"],
    "retail_shipment_status": ["retail.shipments.status"],
    "customer_status": ["retail.customers.status"],
    "logistics_invoice_status": ["logistics.invoices.status"],
    "logistics_shipment_status": ["logistics.shipments.status"],
    "submission_status": ["university.assignment_submissions.status"],
    "enrollment_status": ["university.enrollments.status"],
    "scholarship_status": ["university.scholarships.status"],
    "section_status": ["university.sections.status"]
}


class SampleValueProvider(Protocol):
    """Optional read-only source for non-exhaustive categorical value examples."""

    def values_for(self, table_id: str, column: str, data_type: str) -> list[str]: ...


@dataclass(frozen=True)
class StaticSampleValueProvider:
    values: dict[str, list[str]]

    def values_for(self, table_id: str, column: str, data_type: str) -> list[str]:
        del data_type
        return self.values.get(f"{table_id}.{column}", [])


class ContextColumn(BaseModel):
    name: str
    data_type: str
    nullable: bool
    description: str | None = None
    sample_values: list[str] = Field(default_factory=list)


from sql.plan_models import normalize_table

class ContextTable(BaseModel):
    table_id: str
    description: str | None = None
    columns: list[ContextColumn]
    primary_keys: list[str] = Field(default_factory=list)
    foreign_keys: list[dict] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def normalize_table_name(cls, data: Any) -> Any:
        if isinstance(data, dict) and "table_id" in data:
            data["table_id"] = normalize_table(data["table_id"])
        return data

    def column_map(self) -> dict[str, ContextColumn]:
        return {column.name: column for column in self.columns}


class ContextEdge(BaseModel):
    source_table: str
    target_table: str
    source_columns: list[str]
    target_columns: list[str]

    @model_validator(mode="before")
    @classmethod
    def normalize_tables(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "source_table" in data:
                data["source_table"] = normalize_table(data["source_table"])
            if "target_table" in data:
                data["target_table"] = normalize_table(data["target_table"])
        return data

    @classmethod
    def from_fk(cls, edge: ForeignKeyEdge) -> "ContextEdge":
        return cls(
            source_table=normalize_table(edge.source),
            target_table=normalize_table(edge.target),
            source_columns=list(edge.source_columns),
            target_columns=list(edge.target_columns),
        )


class SchemaContext(BaseModel):
    question: str
    dataset: str
    candidate_table_ids: list[str]
    tables: list[ContextTable]
    foreign_key_graph: list[ContextEdge]
    semantic_concepts: dict[str, list[str]] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def normalize_candidates(cls, data: Any) -> Any:
        if isinstance(data, dict) and "candidate_table_ids" in data:
            data["candidate_table_ids"] = [normalize_table(t) for t in data["candidate_table_ids"]]
        return data

    def table_map(self) -> dict[str, ContextTable]:
        return {table.table_id: table for table in self.tables}

    def column(self, table_id: str, column: str) -> ContextColumn | None:
        table = self.table_map().get(table_id)
        return table.column_map().get(column) if table else None

    def to_planner_payload(self) -> dict:
        return self.model_dump(mode="json")


class SchemaContextBuilder:
    """Uses the persisted schema cache, never inferred or invented metadata."""

    def __init__(self, output_dir: Path, sample_values: SampleValueProvider | None = None):
        self.output_dir = output_dir
        self.sample_values = sample_values
        self._raw_tables = self._load_raw_tables()

    def _load_raw_tables(self) -> dict[str, dict]:
        tables: dict[str, dict] = {}
        for table_file in (self.output_dir / "tables").rglob("*.json"):
            raw = json.loads(table_file.read_text(encoding="utf-8"))
            tables[f"{raw['database']}.{raw['schema']}.{raw['table']}"] = raw
        return tables

    def build(self, question: str, retrieval: RetrievalResult) -> SchemaContext:
        if not retrieval.answerability.answerable or not retrieval.dataset:
            raise ValueError("Cannot build planner context for an unsupported question.")
        tables: list[ContextTable] = []
        for table_id in retrieval.table_ids:
            raw = self._raw_tables.get(table_id)
            if raw is None:
                raise ValueError(f"Retrieved table is absent from persisted schema metadata: {table_id}")
            metadata = raw["metadata"]
            columns = []
            for column in metadata.get("columns", []):
                samples = self.sample_values.values_for(table_id, column["column_name"], column["data_type"]) if self.sample_values else []
                columns.append(
                    ContextColumn(
                        name=column["column_name"],
                        data_type=column["data_type"],
                        nullable=bool(column["is_nullable"]),
                        description=column.get("comment"),
                        sample_values=samples,
                    )
                )
            tables.append(
                ContextTable(
                    table_id=table_id,
                    description=metadata.get("table_comments") or raw.get("description", {}).get("purpose"),
                    columns=columns,
                    primary_keys=metadata.get("primary_keys", []),
                    foreign_keys=metadata.get("foreign_keys", []),
                )
            )
        return SchemaContext(
            question=question,
            dataset=retrieval.dataset,
            candidate_table_ids=[candidate.table_id for candidate in retrieval.semantic_candidates],
            tables=tables,
            foreign_key_graph=[ContextEdge.from_fk(edge) for edge in retrieval.edges],
            semantic_concepts=SEMANTIC_CONCEPTS,
        )
