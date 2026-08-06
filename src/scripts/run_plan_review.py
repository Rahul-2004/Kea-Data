"""Run a protected, plan-only review for two development questions per dataset/category."""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path

from app.config import get_settings
from schema_indexer.embedder import MistralEmbeddingFunction
from schema_indexer.retrieval import SchemaCatalog, SchemaRetriever
from schema_indexer.sql.context import SchemaContextBuilder
from schema_indexer.sql.planner import LogicalPlanner, MistralPlanProvider
from schema_indexer.sql.sample_values import PostgresSampleValueProvider
from schema_indexer.vector_store import get_collection


DATASETS = ("retail", "logistics", "university")
CATEGORIES = ("aggregation", "date_period", "ranking", "advanced_multi_hop", "status_failure")


def select_review_rows(answers: list[dict], split: dict) -> list[dict]:
    development_ids = set(split["development_ids"])
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for answer in answers:
        if answer.get("answerable") and answer["id"] in development_ids:
            grouped[(answer["dataset"], answer["category"])].append(answer)
    selected: list[dict] = []
    for dataset in DATASETS:
        for category in CATEGORIES:
            choices = sorted(grouped[(dataset, category)], key=lambda answer: answer["id"])
            if len(choices) < 2:
                raise ValueError(f"Development split lacks two questions for {dataset}/{category}.")
            selected.extend(choices[:2])
    return selected


def write_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path = path.with_suffix(".md")
    lines = ["# Logical plan review", "", "This report contains plan-only model outputs; no SQL was generated or executed.", ""]
    for item in report["reviews"]:
        lines.extend([f"## {item['id']} — {item['dataset']} / {item['category']}", "", f"Question: {item['question']}", ""])
        lines.extend(["Planner response:", "", "```json", json.dumps(item.get("plan"), indent=2), "```", ""])
        lines.extend([f"Validation: {'valid' if item.get('validation', {}).get('valid') else 'invalid'}", ""])
        for error in item.get("validation", {}).get("errors", []):
            lines.append(f"- Error: {error}")
        for warning in item.get("validation", {}).get("warnings", []):
            lines.append(f"- Warning: {warning}")
        if item.get("planner_error"):
            lines.extend([f"- Planner error: {item['planner_error']}", ""])
        lines.extend(["", "Reference answer:", "", item["reference_answer"], ""])
    markdown_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 30 structured logical plans for manual review")
    parser.add_argument("reference_answers", type=Path)
    parser.add_argument("benchmark_split", type=Path)
    parser.add_argument("--output", type=Path, default=Path("output/plan_review.json"))
    parser.add_argument("--schema-output", type=Path, default=Path("output"))
    parser.add_argument("--sample-values", action="store_true", help="Read up to 12 distinct values for contextual text/boolean columns")
    parser.add_argument("--all", action="store_true", help="Evaluate all reference questions instead of the protected 30-question development review")
    args = parser.parse_args()

    answers = json.loads(args.reference_answers.read_text(encoding="utf-8"))
    split = json.loads(args.benchmark_split.read_text(encoding="utf-8"))
    rows = answers if args.all else select_review_rows(answers, split)
    settings = get_settings()
    if not settings.mistral_api_key:
        raise SystemExit("mistral_api_key is required")

    embedder = MistralEmbeddingFunction(settings.mistral_api_key.get_secret_value(), settings.mistral_minimum_interval_seconds)
    collection = get_collection(args.schema_output / "chroma_db", settings.mistral_api_key.get_secret_value(), embedding_function=embedder)
    retriever = SchemaRetriever(collection, SchemaCatalog.load(args.schema_output), candidate_count=8, query_embedding_function=embedder)
    samples = PostgresSampleValueProvider(settings.database_url) if args.sample_values else None
    context_builder = SchemaContextBuilder(args.schema_output, sample_values=samples)
    planner = LogicalPlanner(MistralPlanProvider(settings.mistral_api_key.get_secret_value(), settings.mistral_model, settings.mistral_minimum_interval_seconds))

    report = {
        "selection": {"questions": len(rows), "mode": "all_reference_questions" if args.all else "two_per_dataset_category", "sample_values": args.sample_values},
        "reviews": [],
    }
    for row in rows:
        review = {
            "id": row["id"],
            "dataset": row["dataset"],
            "category": row["category"],
            "question": row["question"],
            "reference_answer": row["answer"],
        }
        try:
            retrieval = retriever.retrieve(row["question"])
            review["retrieval"] = {"dataset": retrieval.dataset, "answerable": retrieval.answerability.answerable, "tables": retrieval.table_ids}
            if not retrieval.answerability.answerable:
                review["planner_error"] = retrieval.answerability.reason
            else:
                attempt = planner.plan(row["question"], context_builder.build(row["question"], retrieval))
                review["plan"] = attempt.plan.model_dump(mode="json")
                review["validation"] = attempt.validation.model_dump(mode="json")
                review["repair_count"] = attempt.repair_count
        except Exception as exc:
            review["planner_error"] = f"{type(exc).__name__}: {exc}"
        report["reviews"].append(review)
        write_report(args.output, report)

    valid = sum(bool(item.get("validation", {}).get("valid")) for item in report["reviews"])
    print(json.dumps({"questions": len(rows), "valid_plans": valid, "invalid_or_unplanned": len(rows) - valid, "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
