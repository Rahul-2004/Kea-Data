"""Run SQL Generation on a batch of plans and evaluate the results."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

from pydantic import ValidationError
from core.config import get_settings
from sql.context import SchemaContextBuilder
from sql.plan_models import LogicalPlan, PlanValidationResult
from sql.sql_generator import (
    SQLGenerator, 
    MistralSQLGeneratorProvider, 
    SQLPromptTemplate
)
from services.embedder import MistralEmbeddingFunction
from core.pipeline import CanonicalPipeline
from sql.sql_validator import SQLValidator
from sql.executor import execute_read_only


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
    
    # Setup Retriever
    pipeline = CanonicalPipeline.build(settings, args.schema_output)
    retriever = pipeline.retriever
    context_builder = pipeline.context_builder
    generator = pipeline.generator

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

        retrieval = retriever.retrieve(review["question"])
        context = context_builder.build(review["question"], retrieval)
        
        validator = SQLValidator(context)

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
            "generator_mode": review.get("sql_generator_mode") or SQLGenerator.mode_for(plan, validation) if hasattr(SQLGenerator, 'mode_for') else "parse_failure_recovery",
            "schema_whitelist_tables": list(validator.allowed_tables),
            "schema_whitelist_columns": [f"{t}.{c}" for t, cols in validator.table_columns.items() for c in cols],
            "sql_generated": False,
            "sql_unresolved": False,
            "sql_parsed": False,
            "sql_schema_valid": False,
            "sql_relationship_valid": False,
            "sql_validation_errors": [],
            "execution_attempted": False,
            "execution_blocked_reason": None,
            "sql": None,
            "error": None
        }
        
        try:
            if result["generator_mode"] == "blocked_semantic_fatal":
                result["execution_blocked_reason"] = "Execution blocked due to semantic-fatal plan errors."
                result["sql_unresolved"] = True
                # Skip generation
            else:
                gen_result = generator.generate(
                    question=review["question"],
                    context=context,
                    plan=plan,
                    validation=validation,
                    generator_mode=result["generator_mode"],
                    raw_planner_response=raw_response,
                    planner_error=planner_error
                )
                result["generator_mode"] = gen_result.generator_mode
                result["sql_generated"] = True
                
                if gen_result.status == "unresolved":
                    result["sql_unresolved"] = True
                    result["execution_blocked_reason"] = f"Unresolved schema concept: {gen_result.unresolved_reason}"
                else:
                    result["sql"] = gen_result.sql
                    
                    sql_validation = validator.validate(gen_result.sql or "")
                    contract_validation = validator.validate_contract(gen_result.sql or "", plan)

                    result["sql_parsed"] = sql_validation.parsed
                    result["sql_schema_valid"] = sql_validation.schema_valid
                    result["sql_relationship_valid"] = sql_validation.relationship_valid
                    result["sql_contract_valid"] = contract_validation.valid
                    result["sql_validation_errors"] = sql_validation.errors
                    
                    execution = execute_read_only(
                        settings.database_url,
                        candidate=gen_result,
                        validation=sql_validation,
                        contract_validation=contract_validation,
                        statement_timeout_ms=settings.statement_timeout_ms,
                        max_result_rows=settings.max_result_rows,
                    )
                
                if execution.blocked:
                    result["execution_blocked_reason"] = execution.blocked_reason
                else:
                    result["execution_attempted"] = True
                    result["execution_error"] = execution.database_error
                    result["rows"] = execution.rows
                    result["columns"] = execution.columns

            if result["sql_schema_valid"]:
                valid_responses += 1
                category_stats[category]["valid"] += 1

            parsed_responses += 1
            mode_counts[gen_result.generator_mode] += 1
            
        except ValidationError as ve:
            result["error"] = f"Validation Error: {ve}"
            parsed_responses += 1
        except Exception as exc:
            result["error"] = f"Error: {exc}"

        report["results"].append(result)
        
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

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
            f"**Schema Valid**: {res['sql_schema_valid']}"
        ])
        if res.get("sql"):
            md_lines.extend([
                "**SQL**:",
                "```sql",
                res["sql"],
                "```"
            ])
        if res.get("execution_blocked_reason"):
            md_lines.extend([
                f"**Blocked Reason**: {res['execution_blocked_reason']}"
            ])
        if res.get("error"):
            md_lines.extend([
                f"**Error**: {res['error']}"
            ])
        md_lines.append("")

    args.output_md.write_text("\n".join(md_lines), encoding="utf-8")
    
    print("\nMetric Result")
    print("========================================================================")
    print(f"Structurally valid SQL, answerable questions {valid_responses} / {total} ({(valid_responses/total)*100 if total else 0:.2f}%)")
    print("------------------------------------------------------------------------")
    print(f"SQL responses parsed, answerable questions {parsed_responses} / {total}")
    for cat, stats in category_stats.items():
        cat_total = stats["total"]
        cat_valid = stats["valid"]
        print(f"Category {cat}: {cat_valid}/{cat_total} ({(cat_valid/cat_total)*100 if cat_total else 0:.2f}%)")

if __name__ == "__main__":
    main()
