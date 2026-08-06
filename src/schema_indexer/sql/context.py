"""Build the exact schema package supplied to the logical planner."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, Field

from schema_indexer.retrieval import ForeignKeyEdge, RetrievalResult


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


class ContextTable(BaseModel):
    table_id: str
    description: str | None = None
    columns: list[ContextColumn]
    primary_keys: list[str] = Field(default_factory=list)
    foreign_keys: list[dict] = Field(default_factory=list)

    def column_map(self) -> dict[str, ContextColumn]:
        return {column.name: column for column in self.columns}


class ContextEdge(BaseModel):
    source_table: str
    target_table: str
    source_columns: list[str]
    target_columns: list[str]

    @classmethod
    def from_fk(cls, edge: ForeignKeyEdge) -> "ContextEdge":
        return cls(
            source_table=edge.source,
            target_table=edge.target,
            source_columns=list(edge.source_columns),
            target_columns=list(edge.target_columns),
        )


class SchemaContext(BaseModel):
    question: str
    dataset: str
    candidate_table_ids: list[str]
    tables: list[ContextTable]
    foreign_key_graph: list[ContextEdge]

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
        )
