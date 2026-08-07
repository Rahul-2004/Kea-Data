"""Dataset-aware retrieval that returns a connected declared-FK subgraph, never SQL."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Any, Callable, Protocol


STOP_WORDS = {
    "a", "an", "and", "are", "at", "by", "do", "for", "from", "how", "in", "is", "of", "on", "or", "the", "to", "was", "were", "what", "when", "which", "who", "with", "all", "any", "each", "their", "than", "that", "this", "these", "those", "show", "give", "list", "find", "get", "tell", "me", "please", "count", "many", "much", "number", "total", "average", "avg", "sum", "per", "last", "next", "current", "latest", "between", "over", "under", "after", "before",
    # Dataset labels route the request, but should not make every table appear relevant.
    "retail", "logistics", "university",
}


class ChromaCollection(Protocol):
    def query(self, **kwargs: Any) -> dict[str, Any]: ...


def _tokens(value: str) -> set[str]:
    value = re.sub(r"([a-z])([A-Z])", r"\1 \2", value)
    result: set[str] = set()
    for token in re.findall(r"[a-z0-9]+", value.lower().replace("_", " ")):
        result.add(token)
        if len(token) > 3 and token.endswith("ies"):
            result.add(token[:-3] + "y")
        elif len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            result.add(token[:-1])
    return result


def _content_tokens(question: str) -> set[str]:
    return {term for term in _tokens(question) if term not in STOP_WORDS and not term.isdigit()}


def _overlap_score(query_terms: set[str], evidence_terms: set[str]) -> float:
    return len(query_terms & evidence_terms) / len(query_terms) if query_terms else 0.0


@dataclass(frozen=True)
class ForeignKeyEdge:
    source: str
    target: str
    source_columns: tuple[str, ...]
    target_columns: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"source_table": self.source, "target_table": self.target, "source_columns": list(self.source_columns), "target_columns": list(self.target_columns), "relationship_type": "declared_foreign_key"}


@dataclass
class TableSchema:
    table_id: str
    dataset: str
    table: str
    columns: tuple[str, ...]
    table_terms: set[str]
    column_terms: set[str]
    schema_terms: set[str]


@dataclass
class Candidate:
    table_id: str
    vector_similarity: float
    column_similarity: float
    schema_similarity: float
    dataset_match: float
    semantic_score: float
    graph_distance: int | None = None
    connector_score: float = 0.0
    final_score: float = 0.0
    is_bridge: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AnswerabilityEvidence:
    answerable: bool
    reason: str
    best_vector_similarity: float
    best_column_similarity: float
    schema_coverage: float
    matched_schema_terms: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RetrievalResult:
    question: str
    dataset: str | None
    dataset_scores: dict[str, float]
    answerability: AnswerabilityEvidence
    semantic_candidates: list[Candidate]
    tables: list[Candidate]
    edges: list[ForeignKeyEdge]
    status: str = "resolved"
    unresolved_reason: str | None = None
    unresolved_concepts: list[str] | None = None

    @property
    def table_ids(self) -> list[str]:
        return [candidate.table_id for candidate in self.tables]

    def to_dict(self) -> dict[str, Any]:
        return {"question": self.question, "dataset": self.dataset, "dataset_scores": self.dataset_scores, "answerability": self.answerability.to_dict(), "semantic_candidates": [candidate.to_dict() for candidate in self.semantic_candidates], "tables": [candidate.to_dict() for candidate in self.tables], "edges": [edge.to_dict() for edge in self.edges], "status": self.status, "unresolved_reason": self.unresolved_reason, "unresolved_concepts": self.unresolved_concepts}



@dataclass
class SchemaCatalog:
    tables: dict[str, TableSchema]
    edges: list[ForeignKeyEdge]
    adjacency: dict[str, set[str]]
    dataset_terms: dict[str, set[str]]

    @classmethod
    def load(cls, output_dir: Path) -> "SchemaCatalog":
        tables: dict[str, TableSchema] = {}
        for table_file in (output_dir / "tables").rglob("*.json"):
            raw = json.loads(table_file.read_text(encoding="utf-8"))
            database, dataset, table = raw["database"], raw["schema"], raw["table"]
            metadata = raw.get("metadata", {})
            columns = tuple(column["column_name"] for column in metadata.get("columns", []))
            comments = " ".join(str(value) for value in [metadata.get("table_comments", ""), *(column.get("comment") or "" for column in metadata.get("columns", [])), json.dumps(raw.get("description", {}))])
            table_terms, column_terms = _tokens(table), set().union(*(_tokens(column) for column in columns)) if columns else set()
            table_id = f"{database}.{dataset}.{table}"
            tables[table_id] = TableSchema(table_id, dataset, table, columns, table_terms, column_terms, table_terms | column_terms | _tokens(comments))

        edges: list[ForeignKeyEdge] = []
        adjacency: dict[str, set[str]] = defaultdict(set)
        for relationship in json.loads((output_dir / "relationships.json").read_text(encoding="utf-8")):
            source = ".".join((relationship["source_database"], relationship["source_schema"], relationship["source_table"]))
            target = ".".join((relationship["target_database"], relationship["target_schema"], relationship["target_table"]))
            if source not in tables or target not in tables:
                continue
            edges.append(ForeignKeyEdge(source, target, tuple(relationship["source_columns"]), tuple(relationship["target_columns"])))
            adjacency[source].add(target)
            adjacency[target].add(source)
        dataset_terms: dict[str, set[str]] = defaultdict(set)
        for table in tables.values():
            dataset_terms[table.dataset].update(table.schema_terms)
        return cls(tables, edges, adjacency, dict(dataset_terms))

    def tables_in_dataset(self, dataset: str) -> list[TableSchema]:
        return [table for table in self.tables.values() if table.dataset == dataset]

    def shortest_path(self, start: str, destinations: set[str], max_hops: int) -> list[str] | None:
        if start in destinations:
            return [start]
        queue: deque[list[str]] = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            if len(path) - 1 >= max_hops:
                continue
            for neighbor in self.adjacency.get(path[-1], set()):
                if neighbor in visited or self.tables[neighbor].dataset != self.tables[start].dataset:
                    continue
                next_path = [*path, neighbor]
                if neighbor in destinations:
                    return next_path
                visited.add(neighbor)
                queue.append(next_path)
        return None

    def edges_for(self, table_ids: set[str]) -> list[ForeignKeyEdge]:
        return [edge for edge in self.edges if edge.source in table_ids and edge.target in table_ids]



@dataclass
class SchemaRetriever:
    """Route, retrieve 5--10 candidates, rerank, then connect evidence-backed anchors."""

    collection: ChromaCollection
    catalog: SchemaCatalog
    candidate_count: int = 8
    max_subgraph_tables: int = 10
    max_fk_hops: int = 4
    max_graph_anchors: int = 5
    min_schema_coverage: float = 0.34
    min_vector_similarity: float = 0.20
    query_embedding_function: Callable[[list[str]], list[list[float]]] | None = None
    mode: str = "semantic"
    extractor: Any | None = None
    registry: Any | None = None

    def retrieve(self, question: str) -> RetrievalResult:
        if self.mode == "semantic":
            if self.extractor is None:
                raise ValueError("Semantic retrieval requires ConceptExtractor")
            if self.registry is None:
                raise ValueError("Semantic retrieval requires SemanticRegistry")
            return self._retrieve_semantic(question)
        elif self.mode == "legacy":
            return self._retrieve_legacy(question)
        raise ValueError(f"Unknown retrieval mode: {self.mode}")

    def _retrieve_semantic(self, question: str) -> RetrievalResult:
        extraction = self.extractor.extract(question)
        
        required_concepts = []
        for c in extraction.concepts:
            if c.required:
                required_concepts.append(c.normalized_concept or c.source_phrase)
                
        # Expand known metrics
        for c in list(required_concepts):
            metric = self.registry.get_metric(c)
            if metric:
                for dep in metric.required_dependencies:
                    if dep.required and dep.concept not in required_concepts:
                        required_concepts.append(dep.concept)
                        
        dataset_scores, route_candidates = self._route_semantic(question, required_concepts)
        dataset = max(dataset_scores, key=dataset_scores.get) if dataset_scores else None
        
        if dataset is None:
            evidence = AnswerabilityEvidence(False, "No indexed datasets are available.", 0.0, 0.0, 0.0, [])
            return RetrievalResult(question, None, {}, evidence, [], [], [], status="unresolved", unresolved_reason="No datasets")
            
        # Check coverage
        dataset_terms = self.catalog.dataset_terms.get(dataset, set())
        unresolved = [c for c in required_concepts if not _tokens(c).intersection(dataset_terms)]
        
        if unresolved:
            evidence = AnswerabilityEvidence(False, f"Missing required semantic dependencies: {unresolved}", 0.0, 0.0, 0.0, [])
            return RetrievalResult(question, dataset, dataset_scores, evidence, [], [], [], status="unresolved", unresolved_reason=f"Missing required semantic dependency: {unresolved[0]}", unresolved_concepts=unresolved)
            
        query_terms = _content_tokens(question)
        for c in required_concepts:
            query_terms.update(_tokens(c))
            
        candidates = self._rank_candidates(query_terms, route_candidates[dataset], dataset_scores[dataset])
        evidence = self._answerability(query_terms, candidates, dataset)
        if not evidence.answerable:
            return RetrievalResult(question, dataset, dataset_scores, evidence, candidates, [], [])
        tables = self._expand_foreign_keys(candidates)
        return RetrievalResult(question, dataset, dataset_scores, evidence, candidates, tables, self.catalog.edges_for(set(result.table_id for result in tables)))

    def _route_semantic(self, question: str, required_concepts: list[str]) -> tuple[dict[str, float], dict[str, list[dict[str, Any]]]]:
        scores: dict[str, float] = {}
        candidates_by_dataset: dict[str, list[dict[str, Any]]] = {}
        query_embedding = self.query_embedding_function([question])[0] if self.query_embedding_function else None
        
        for dataset in sorted({table.dataset for table in self.catalog.tables.values()}):
            dataset_terms = self.catalog.dataset_terms.get(dataset, set())
            
            all_candidates = {}
            # global query
            for cand in self._chroma_query(question, dataset, self.candidate_count, query_embedding):
                all_candidates[cand["table_id"]] = cand
                
            # independent concept queries
            for concept in required_concepts:
                concept_emb = self.query_embedding_function([concept])[0] if self.query_embedding_function else None
                for cand in self._chroma_query(concept, dataset, 3, concept_emb):
                    if cand["table_id"] not in all_candidates or cand["distance"] < all_candidates[cand["table_id"]]["distance"]:
                        all_candidates[cand["table_id"]] = cand
                        
            candidates = list(all_candidates.values())
            candidates_by_dataset[dataset] = candidates
            
            best_vector = max((1.0 - item["distance"] for item in candidates), default=0.0)
            
            resolved = [c for c in required_concepts if _tokens(c).intersection(dataset_terms)]
            coverage = len(resolved) / len(required_concepts) if required_concepts else 1.0
            
            scores[dataset] = 0.70 * coverage + 0.30 * best_vector
            
        return scores, candidates_by_dataset

    def _retrieve_legacy(self, question: str) -> RetrievalResult:

        expanded_question = question
        if self.registry:
            for metric_name, metric in self.registry.metrics.items():
                if metric_name.replace("_", " ") in question.lower():
                    expanded_question += " " + " ".join(dep.concept for dep in metric.required_dependencies)

        query_terms = _content_tokens(expanded_question)
        dataset_scores, route_candidates = self._route(expanded_question, query_terms)
        dataset = max(dataset_scores, key=dataset_scores.get) if dataset_scores else None
        if dataset is None:
            evidence = AnswerabilityEvidence(False, "No indexed datasets are available.", 0.0, 0.0, 0.0, [])
            return RetrievalResult(question, None, {}, evidence, [], [], [])
        candidates = self._rank_candidates(query_terms, route_candidates[dataset], dataset_scores[dataset])
        evidence = self._answerability(query_terms, candidates, dataset)
        if not evidence.answerable:
            return RetrievalResult(question, dataset, dataset_scores, evidence, candidates, [], [])
        tables = self._expand_foreign_keys(candidates)
        return RetrievalResult(question, dataset, dataset_scores, evidence, candidates, tables, self.catalog.edges_for(set(result.table_id for result in tables)))

    def _route(self, question: str, query_terms: set[str]) -> tuple[dict[str, float], dict[str, list[dict[str, Any]]]]:
        """Use per-dataset Chroma filters for routing and then retrieval."""
        scores: dict[str, float] = {}
        candidates_by_dataset: dict[str, list[dict[str, Any]]] = {}
        query_embedding = self.query_embedding_function([question])[0] if self.query_embedding_function else None
        for dataset in sorted({table.dataset for table in self.catalog.tables.values()}):
            candidates = self._chroma_query(question, dataset, self.candidate_count, query_embedding)
            candidates_by_dataset[dataset] = candidates
            best_vector = max((1.0 - item["distance"] for item in candidates), default=0.0)
            scores[dataset] = 0.70 * best_vector + 0.30 * _overlap_score(query_terms, self.catalog.dataset_terms.get(dataset, set()))
        return scores, candidates_by_dataset

    def _chroma_query(self, question: str, dataset: str, count: int, query_embedding: list[float] | None = None) -> list[dict[str, Any]]:
        available = len(self.catalog.tables_in_dataset(dataset))
        if not available:
            return []
        query_args: dict[str, Any] = {"n_results": min(count, available), "where": {"schema": dataset}, "include": ["metadatas", "distances"]}
        query_args["query_embeddings" if query_embedding is not None else "query_texts"] = [query_embedding] if query_embedding is not None else [question]
        result = self.collection.query(**query_args)
        ids, distances, metadatas = (result.get("ids") or [[]])[0], (result.get("distances") or [[]])[0], (result.get("metadatas") or [[]])[0]
        return [{"table_id": table_id, "distance": float(distance), "metadata": metadata or {}} for table_id, distance, metadata in zip(ids, distances, metadatas) if table_id in self.catalog.tables and self.catalog.tables[table_id].dataset == dataset]

    def _rank_candidates(self, query_terms: set[str], raw_candidates: list[dict[str, Any]], dataset_score: float) -> list[Candidate]:
        candidates: list[Candidate] = []
        for raw in raw_candidates:
            table = self.catalog.tables[raw["table_id"]]
            vector = max(0.0, min(1.0, 1.0 - raw["distance"]))
            columns, schema = _overlap_score(query_terms, table.column_terms), _overlap_score(query_terms, table.schema_terms)
            score = 0.52 * vector + 0.10 * dataset_score + 0.28 * columns + 0.10 * schema
            candidates.append(Candidate(table.table_id, vector, columns, schema, 1.0, score, final_score=score))
        return sorted(candidates, key=lambda candidate: (-candidate.semantic_score, candidate.table_id))

    def _answerability(self, query_terms: set[str], candidates: list[Candidate], dataset: str) -> AnswerabilityEvidence:
        if not candidates:
            return AnswerabilityEvidence(False, "No schema candidates were retrieved for the routed dataset.", 0.0, 0.0, 0.0, [])
        coverage = _overlap_score(query_terms, self.catalog.dataset_terms.get(dataset, set()))
        matched = sorted(query_terms & self.catalog.dataset_terms.get(dataset, set()))
        best_vector, best_column = max(candidate.vector_similarity for candidate in candidates), max(candidate.column_similarity for candidate in candidates)
        supported = bool(matched) and coverage >= self.min_schema_coverage and best_vector >= self.min_vector_similarity
        if supported:
            reason = "Question has matching schema/column evidence in the routed dataset."
        elif not matched:
            reason = "No material question concepts occur in the routed schema or its columns."
        elif coverage < self.min_schema_coverage:
            reason = "The schema covers too few material question concepts to support an answer."
        else:
            reason = "Schema terms match, but the semantic retrieval evidence is too weak."
        return AnswerabilityEvidence(supported, reason, best_vector, best_column, coverage, matched)

    def _expand_foreign_keys(self, candidates: list[Candidate]) -> list[Candidate]:
        """Greedy bounded Steiner approximation over strong semantic anchors."""
        if not candidates:
            return []
        best_score = candidates[0].semantic_score
        anchors = [candidate for candidate in candidates if candidate.semantic_score >= 0.60 * best_score and (candidate.column_similarity > 0 or candidate.schema_similarity > 0)]
        anchors = (anchors or candidates[:1])[:self.max_graph_anchors]
        selected_ids, candidate_by_id = {anchors[0].table_id}, {candidate.table_id: candidate for candidate in anchors}
        bridge_use_count: dict[str, int] = defaultdict(int)
        graph_distances: dict[str, int] = {anchors[0].table_id: 0}
        for candidate in anchors[1:]:
            path = self.catalog.shortest_path(candidate.table_id, selected_ids, self.max_fk_hops)
            if path is None or len(selected_ids | set(path)) > self.max_subgraph_tables:
                continue
            path_length = len(path) - 1
            graph_distances[candidate.table_id] = min(graph_distances.get(candidate.table_id, path_length), path_length)
            for index, table_id in enumerate(path[1:-1], start=1):
                distance_to_selected = path_length - index
                graph_distances[table_id] = min(graph_distances.get(table_id, distance_to_selected), distance_to_selected)
                if table_id not in candidate_by_id:
                    bridge_use_count[table_id] += 1
            selected_ids.update(path)
        selected: list[Candidate] = []
        for table_id in selected_ids:
            candidate = candidate_by_id.get(table_id) or Candidate(table_id, 0.0, 0.0, 0.0, 1.0, 0.0, is_bridge=True)
            distance = graph_distances.get(table_id)
            candidate.graph_distance = distance
            candidate.connector_score = bridge_use_count[table_id] / max(1, len(anchors) - 1)
            candidate.final_score = 0.82 * candidate.semantic_score + 0.10 * (1.0 / (1.0 + distance) if distance is not None else 0.0) + 0.08 * candidate.connector_score
            selected.append(candidate)
        return sorted(selected, key=lambda candidate: (-candidate.final_score, candidate.table_id))
