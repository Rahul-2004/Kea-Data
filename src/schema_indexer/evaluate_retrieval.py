"""Evaluate dataset-aware graph retrieval against a JSON benchmark.

The benchmark may provide ``required_tables`` directly, or a reference ``sql``
statement from which table identifiers are extracted. It may be a JSON list or
an object containing a ``questions`` list.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

from app.config import get_settings
from schema_indexer.embedder import MistralEmbeddingFunction
from schema_indexer.retrieval import SchemaCatalog, SchemaRetriever
from schema_indexer.vector_store import get_collection


TABLE_PATTERN = re.compile(
    r"\b(?:from|join)\s+(?:(?P<database>[a-z_][\w]*)\.)?(?P<dataset>retail|logistics|university)\.(?P<table>[a-z_][\w]*)",
    re.IGNORECASE,
)


def _table_ids(record: dict[str, Any], database: str = "kea_data") -> set[str]:
    explicit = record.get("required_tables") or record.get("tables") or []
    if explicit:
        ids = set()
        for table in explicit:
            if table.count(".") == 2:
                ids.add(table)
            elif table.count(".") == 1:
                ids.add(f"{database}.{table}")
            else:
                dataset = record.get("dataset") or record.get("schema")
                if dataset:
                    ids.add(f"{database}.{dataset}.{table}")
        return ids
    return {
        f"{match.group('database') or database}.{match.group('dataset')}.{match.group('table')}"
        for match in TABLE_PATTERN.finditer(record.get("sql") or record.get("reference_sql") or record.get("query") or "")
    }


def _infer_bridges(catalog: SchemaCatalog, required_tables: set[str]) -> set[str]:
    """Infer reference bridge tables as articulation points among required tables."""
    bridges: set[str] = set()
    for candidate in required_tables:
        others = required_tables - {candidate}
        if len(others) < 2:
            continue
        start = next(iter(others))
        seen = {start}
        stack = [start]
        while stack:
            table_id = stack.pop()
            for neighbor in catalog.adjacency.get(table_id, set()):
                if neighbor != candidate and neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        if not others <= seen:
            bridges.add(candidate)
    return bridges


def _safe_divide(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def evaluate(records: list[dict[str, Any]], retriever: SchemaRetriever) -> dict[str, Any]:
    answerable_total = answerable_correct = 0
    route_total = route_correct = 0
    required_count = semantic_at_3 = semantic_at_5 = semantic_at_10 = expanded_found = 0
    bridge_expected = bridge_recovered = 0
    abstain_tp = abstain_fp = abstain_fn = 0

    for record in records:
        question = record.get("question") or record.get("query") or record.get("natural_language_question")
        if not question:
            continue
        expected_answerable = bool(record.get("answerable", True))
        required_tables = _table_ids(record)
        result = retriever.retrieve(question)
        predicted_answerable = result.answerability.answerable

        if expected_answerable:
            answerable_total += 1
            answerable_correct += int(predicted_answerable)
            if not predicted_answerable:
                abstain_fn += 1
            expected_dataset = record.get("dataset") or record.get("schema")
            if expected_dataset is None and required_tables:
                expected_dataset = next(iter(required_tables)).split(".")[1]
            if expected_dataset:
                route_total += 1
                route_correct += int(result.dataset == expected_dataset)

            semantic_ids = [candidate.table_id for candidate in result.semantic_candidates]
            expanded_ids = set(result.table_ids)
            required_count += len(required_tables)
            semantic_at_3 += len(required_tables & set(semantic_ids[:3]))
            semantic_at_5 += len(required_tables & set(semantic_ids[:5]))
            semantic_at_10 += len(required_tables & set(semantic_ids[:10]))
            expanded_found += len(required_tables & expanded_ids)
            expected_bridges = set(record.get("bridge_tables") or []) or _infer_bridges(retriever.catalog, required_tables)
            expected_bridges = {
                bridge if bridge.count(".") == 2 else f"kea_data.{bridge}" for bridge in expected_bridges
            }
            bridge_expected += len(expected_bridges)
            bridge_recovered += len(expected_bridges & expanded_ids)
        elif predicted_answerable:
            abstain_fp += 1
        else:
            abstain_tp += 1

    return {
        "answerable_questions": answerable_total,
        "answerable_retrieval_rate": _safe_divide(answerable_correct, answerable_total),
        "dataset_routing_accuracy": _safe_divide(route_correct, route_total),
        "table_recall": {
            "recall_at_3": _safe_divide(semantic_at_3, required_count),
            "recall_at_5": _safe_divide(semantic_at_5, required_count),
            "recall_at_10": _safe_divide(semantic_at_10, required_count),
            "recall_after_fk_expansion": _safe_divide(expanded_found, required_count),
        },
        "bridge_table_recovery": _safe_divide(bridge_recovered, bridge_expected),
        "abstention": {
            "precision": _safe_divide(abstain_tp, abstain_tp + abstain_fp),
            "recall": _safe_divide(abstain_tp, abstain_tp + abstain_fn),
            "true_abstentions": abstain_tp,
            "missed_abstentions": abstain_fp,
            "false_abstentions": abstain_fn,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate dataset-aware FK graph retrieval")
    parser.add_argument("benchmark", type=Path, help="JSON benchmark with questions and expected schemas/tables")
    parser.add_argument("--output", type=Path, default=Path("output"), help="Indexed schema output directory")
    parser.add_argument("--candidate-count", type=int, default=8, choices=range(5, 11))
    args = parser.parse_args()
    settings = get_settings()
    if not settings.mistral_api_key:
        print("Error: mistral_api_key is required in your .env file or Settings", file=sys.stderr)
        raise SystemExit(1)
    payload = json.loads(args.benchmark.read_text(encoding="utf-8"))
    records = payload.get("questions", payload) if isinstance(payload, dict) else payload
    catalog = SchemaCatalog.load(args.output)
    embedder = MistralEmbeddingFunction(settings.mistral_api_key.get_secret_value(), settings.mistral_minimum_interval_seconds)
    collection = get_collection(args.output / "chroma_db", settings.mistral_api_key.get_secret_value(), embedding_function=embedder)
    metrics = evaluate(records, SchemaRetriever(collection, catalog, candidate_count=args.candidate_count, query_embedding_function=embedder))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
