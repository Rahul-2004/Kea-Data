from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field

class GrainRef(BaseModel):
    entity_concept: str
    table: str | None = None
    identifier_columns: list[str] = []

class ExtractedConcept(BaseModel):
    source_phrase: str
    normalized_concept: str | None = None
    concept_type: Literal[
        "entity",
        "dimension",
        "measure",
        "metric",
        "status_concept",
        "status_literal",
        "temporal",
        "relationship_state",
        "unit",
        "population",
        "filter",
        "unknown",
    ]
    required: bool = True
    consumed_by_metric: str | None = None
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
    aliases: list[str] = []
    base_entity: str
    required_concepts: list[str] = []
    
    numerator: dict | None = None
    denominator: dict | None = None
    eligible_population: dict | None = None
    
    result_unit: str | None = None
    
    required_grain: str | None = None
    input_grain: GrainRef | None = None
    grouping_grain: GrainRef | None = None
    numerator_grain: GrainRef | None = None
    denominator_grain: GrainRef | None = None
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

class RetrievedTableRole(BaseModel):
    table: str
    role: Literal[
        "required_dependency",
        "bridge",
        "optional_context",
        "retrieval_candidate",
    ]
    supporting_concepts: list[str]

class VerifiedJoinEdge(BaseModel):
    source_table: str
    source_columns: list[str]
    target_table: str
    target_columns: list[str]
    relationship_type: str

class VerifiedJoinPath(BaseModel):
    from_table: str
    to_table: str
    edges: list[VerifiedJoinEdge]

class SemanticUnit(BaseModel):
    name: str
    dimension: str | None
