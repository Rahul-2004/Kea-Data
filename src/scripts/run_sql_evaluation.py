"""Run SQL Generation on a batch of plans and evaluate the results."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

from pydantic import ValidationError
from app.config import get_settings
from schema_indexer.sql.context import SchemaContextBuilder
from schema_indexer.sql.plan_models import LogicalPlan, PlanValidationResult
from schema_indexer.sql.sql_generator import (
    SQLGenerator, 
    MistralSQLGeneratorProvider, 
    SQLPromptTemplate
)
from schema_indexer.embedder import MistralEmbeddingFunction
from schema_indexer.retrieval import SchemaCatalog, SchemaRetriever
from schema_indexer.vector_store import get_collection




def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plans", type=Path, default=Path("output/plan_evaluation_150.json"))
    parser.add_argument("--schema-output", type=Path, default=Path("output"))
    parser.add_argument("--output-json", type=Path, default=Path("output/sql_evaluation_150.json"))
    parser.add_argument("--output-md", type=Path, default=Path("output/sql_evaluation_150.md"))
    args = parser.parse_args()

    settings = get_settings()
    if not settings.mistral_api_key:
        print("Error: mistral_api_key is required.")
        sys.exit(1)
        
    provider = MistralSQLGeneratorProvider(
        settings.mistral_api_key.get_secret_value(),
        settings.mistral_model,
        settings.mistral_minimum_interval_seconds
    )
    generator = SQLGenerator(provider=provider, prompt=SQLPromptTemplate())
    
    # Setup Retriever to recreate retrieval results properly
    embedder = MistralEmbeddingFunction(settings.mistral_api_key.get_secret_value())
    collection = get_collection(args.schema_output / "chroma_db", settings.mistral_api_key.get_secret_value())
    retriever = SchemaRetriever(collection, SchemaCatalog.load(args.schema_output), candidate_count=8, query_embedding_function=embedder)
    
    context_builder = SchemaContextBuilder(args.schema_output, sample_values=None)

    data = json.loads(args.plans.read_text(encoding="utf-8"))
    reviews = data.get("reviews", [])
    
    report = {
        "selection": data.get("selection", {}),
        "results": []
    }

    parsed_responses = 0
    valid_responses = 0
    category_stats = defaultdict(lambda: {"total": 0, "valid": 0})
    mode_counts = defaultdict(int)

    for idx, review in enumerate(reviews):
        print(f"Processing {idx+1}/{len(reviews)}: {review['id']}")
        retrieval_data = review.get("retrieval", {})
        if not retrieval_data.get("answerable", False):
            continue

        # Recreate retrieval properly using the Retriever
        retrieval = retriever.retrieve(review["question"])
        
        # Build schema context
        context = context_builder.build(review["question"], retrieval)

        plan_dict = review.get("plan")
        validation_dict = review.get("validation")
        planner_error = review.get("planner_error")
        raw_response = review.get("raw_planner_response")

        plan = None
        if plan_dict:
            try:
                plan = LogicalPlan.model_validate(plan_dict)
            except Exception:
                pass
                
        validation = None
        if validation_dict:
            try:
                validation = PlanValidationResult.model_validate(validation_dict)
            except Exception:
                pass

        category = review["category"]
        category_stats[category]["total"] += 1

        result = {
            "id": review["id"],
            "dataset": review["dataset"],
            "category": category,
            "question": review["question"],
            "generator_mode": SQLGenerator.mode_for(plan, validation),
            "parsed": False,
            "valid": False,
            "error": None
        }
        
        try:
            gen_result = generator.generate(
                question=review["question"],
                context=context,
                plan=plan,
                validation=validation,
                raw_planner_response=raw_response,
                planner_error=planner_error
            )
            result["parsed"] = True
            result["valid"] = True
            result["sql"] = gen_result.sql
            result["cited_tables"] = gen_result.cited_tables
            result["cited_columns"] = gen_result.cited_columns
            result["generator_mode_used"] = gen_result.generator_mode
            
            parsed_responses += 1
            valid_responses += 1
            category_stats[category]["valid"] += 1
            mode_counts[gen_result.generator_mode] += 1
            
        except ValidationError as ve:
            result["parsed"] = True
            result["error"] = f"Validation Error: {ve}"
            parsed_responses += 1
        except Exception as exc:
            result["error"] = f"Error: {exc}"

        report["results"].append(result)
        
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    total = len([r for r in reviews if r.get("retrieval", {}).get("answerable")])
    
    md_lines = [
        "# SQL Generation Evaluation Report", "",
        "## Metric Result", 
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ━━━━━━━━━━━━━━━━━━━━",
        f"Structurally valid SQL, answerable questions {valid_responses} / {total} ({(valid_responses/total)*100 if total else 0:.2f}%)",
        "──────────────────────────────────────────────────── ────────────────────",
        f"SQL responses parsed, answerable questions {parsed_responses} / {total}",
        "──────────────────────────────────────────────────── ────────────────────",
    ]
    for mode, count in mode_counts.items():
        md_lines.extend([
            f"Mode used ({mode}): {count}",
            "──────────────────────────────────────────────────── ────────────────────"
        ])
        
    md_lines.append("")
    md_lines.append("By category:")
    for cat, stats in category_stats.items():
        cat_total = stats["total"]
        cat_valid = stats["valid"]
        md_lines.append(f"{cat} ({cat_valid}/{cat_total}, {(cat_valid/cat_total)*100 if cat_total else 0:.2f}% valid)")

    md_lines.extend(["", "## Detailed Results", ""])
    for res in report["results"]:
        md_lines.extend([
            f"### {res['id']} - {res['category']}",
            f"**Question**: {res['question']}",
            f"**Mode**: {res['generator_mode']}",
            f"**Valid**: {res['valid']}"
        ])
        if res.get("sql"):
            md_lines.extend([
                "**SQL**:",
                "```sql",
                res["sql"],
                "```"
            ])
        if res.get("error"):
            md_lines.extend([
                f"**Error**: {res['error']}"
            ])
        md_lines.append("")

    args.output_md.write_text("\n".join(md_lines), encoding="utf-8")
    
    print("\nMetric Result")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ━━━━━━━━━━━━━━━━━━━━")
    print(f"Structurally valid SQL, answerable questions {valid_responses} / {total} ({(valid_responses/total)*100 if total else 0:.2f}%)")
    print("──────────────────────────────────────────────────── ────────────────────")
    print(f"SQL responses parsed, answerable questions {parsed_responses} / {total}")
    for cat, stats in category_stats.items():
        cat_total = stats["total"]
        cat_valid = stats["valid"]
        print(f"Category {cat}: {cat_valid}/{cat_total} ({(cat_valid/cat_total)*100 if cat_total else 0:.2f}%)")

if __name__ == "__main__":
    main()
