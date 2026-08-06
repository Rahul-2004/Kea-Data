import argparse
import json
from pathlib import Path
import sys

from app.config import get_settings
from schema_indexer.embedder import MistralEmbeddingFunction
from schema_indexer.retrieval import SchemaCatalog, SchemaRetriever
from schema_indexer.vector_store import get_collection


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrieve a dataset-aware connected schema subgraph")
    parser.add_argument("query", type=str, help="Natural language question to ground in the schema")
    parser.add_argument(
        "--candidates", type=int, default=8, choices=range(5, 11),
        help="Semantic candidates to retrieve before FK expansion",
    )
    parser.add_argument(
        "--max-tables", type=int, default=10, choices=range(1, 13),
        help="Maximum connected tables in the returned subgraph",
    )
    parser.add_argument("--db-path", type=Path, default=Path("output/chroma_db"), help="Path to ChromaDB directory")
    parser.add_argument("--output", type=Path, default=Path("output"), help="Schema metadata and relationship directory")
    parser.add_argument("--json", action="store_true", help="Emit a machine-readable retrieval result")
    args = parser.parse_args()

    settings = get_settings()
    if not settings.mistral_api_key:
        print("Error: mistral_api_key is required in your .env file or Settings", file=sys.stderr)
        raise SystemExit(1)

    try:
        embedder = MistralEmbeddingFunction(settings.mistral_api_key.get_secret_value(), settings.mistral_minimum_interval_seconds)
        collection = get_collection(args.db_path, settings.mistral_api_key.get_secret_value(), embedding_function=embedder)
        catalog = SchemaCatalog.load(args.output)
        result = SchemaRetriever(
            collection=collection,
            catalog=catalog,
            candidate_count=args.candidates,
            max_subgraph_tables=args.max_tables,
            query_embedding_function=embedder,
        ).retrieve(args.query)
    except Exception as exc:
        print(f"Error retrieving schema subgraph: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
        return

    print(f"\nQuestion: {args.query}")
    print(f"Dataset: {result.dataset}")
    print("Dataset scores: " + ", ".join(f"{name}={score:.3f}" for name, score in sorted(result.dataset_scores.items())))
    print(f"Answerable: {result.answerability.answerable} ({result.answerability.reason})")
    if not result.answerability.answerable:
        return
    print("\nConnected tables:")
    for candidate in result.tables:
        bridge = " [bridge]" if candidate.is_bridge else ""
        print(f"- {candidate.table_id}{bridge} score={candidate.final_score:.3f}")
    print("\nDeclared FK edges:")
    for edge in result.edges:
        print(f"- {edge.source} ({', '.join(edge.source_columns)}) -> {edge.target} ({', '.join(edge.target_columns)})")


if __name__ == "__main__":
    main()
