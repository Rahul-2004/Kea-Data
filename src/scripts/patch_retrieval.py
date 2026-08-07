import os
import re

file_path = "C:/Users/Rahul/Desktop/Kea Data/src/retrieval/retrieval.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update RetrievalResult to include unresolved status
replacement_1 = """@dataclass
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
"""

content = re.sub(
    r"@dataclass\s+class RetrievalResult:.*?def to_dict\(self\) -> dict\[str, Any\]:.*?(?=\n\n\n@dataclass)",
    replacement_1,
    content,
    flags=re.DOTALL
)

# 2. Update SchemaRetriever
replacement_2 = """@dataclass
class SchemaRetriever:
    \"\"\"Route, retrieve 5--10 candidates, rerank, then connect evidence-backed anchors.\"\"\"

    collection: ChromaCollection
    catalog: SchemaCatalog
    candidate_count: int = 8
    max_subgraph_tables: int = 10
    max_fk_hops: int = 4
    max_graph_anchors: int = 5
    min_schema_coverage: float = 0.34
    min_vector_similarity: float = 0.20
    query_embedding_function: Callable[[list[str]], list[list[float]]] | None = None
    extractor: Any | None = None
    registry: Any | None = None

    def retrieve(self, question: str) -> RetrievalResult:
        if self.extractor is not None and self.registry is not None:
            return self._retrieve_semantic(question)
        return self._retrieve_legacy(question)

    def _retrieve_semantic(self, question: str) -> RetrievalResult:
        extraction = self.extractor.extract(question)
        
        required_concepts = []
        for c in extraction.concepts:
            if c.required:
                required_concepts.append(c.concept)
                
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
"""

content = re.sub(
    r"@dataclass\s+class SchemaRetriever:.*?def retrieve\(self, question: str\) -> RetrievalResult:",
    replacement_2,
    content,
    flags=re.DOTALL
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Patched retrieval.py successfully.")
