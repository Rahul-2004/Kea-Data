from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field

class ExtractedConcept(BaseModel):
    concept: str
    source_phrase: str
    concept_type: Literal[
        "entity",
        "dimension",
        "measure",
        "metric",
        "filter",
        "temporal",
        "status",
        "relationship",
        "unit",
        "unknown",
    ]
    required: bool = True
    confidence: float | None = None

class ConceptExtractionResult(BaseModel):
    concepts: list[ExtractedConcept]
    metric_concepts: list[str]
    entity_concepts: list[str]
    unresolved_phrases: list[str]

class SemanticBinding(BaseModel):
    concept: str
    dataset: str
    table: str
    column: str | None = None
    binding_type: Literal[
        "entity",
        "dimension",
        "measure",
        "temporal",
        "status",
        "identifier",
        "label",
    ]
    authoritative: bool = False
    unit: str | None = None

class EntityDefinition(BaseModel):
    concept: str
    dataset: str
    table: str
    identifier_columns: list[str]
    label_columns: list[str]
    fact_relationships: list[str]

class MetricDependency(BaseModel):
    concept: str
    required: bool = True
    role: Literal[
        "numerator",
        "denominator",
        "grouping",
        "filter",
        "temporal",
        "measure",
        "entity",
    ]

class MetricDefinition(BaseModel):
    name: str
    aliases: list[str]
    unit: str | None

    required_dependencies: list[MetricDependency]

    eligible_population_rules: list[dict]
    numerator_definition: dict | None
    denominator_definition: dict | None

    required_grain: str | None
    allowed_datasets: list[str] | None = None

class SemanticResolutionResult(BaseModel):
    resolved_bindings: list[SemanticBinding]
    unresolved_required: list[str]
    unresolved_optional: list[str]
    ambiguous_bindings: list[str]
    complete: bool

class DatasetRoutingCandidate(BaseModel):
    dataset: str
    vector_score: float
    lexical_score: float
    concept_coverage_score: float

    resolved_concepts: list[str]
    unresolved_concepts: list[str]

    entity_matches: list[str]
    metric_dependencies: list[str]
    relationship_evidence: list[str]

    final_score: float

class DatasetRoutingResult(BaseModel):
    selected_dataset: str | None
    candidates: list[DatasetRoutingCandidate]
    ambiguous: bool
    routing_reason: str | None

class ConceptRetrievalEvidence(BaseModel):
    concept: str
    candidate_tables: list[str]
    candidate_columns: list[str]
    scores: list[float]

class UnresolvedResult(BaseModel):
    status: Literal["unresolved"] = "unresolved"
    stage: str
    reason: str
    unresolved_concepts: list[str]
    available_evidence: list[str]

class SemanticUnit(BaseModel):
    name: str
    dimension: str | None
