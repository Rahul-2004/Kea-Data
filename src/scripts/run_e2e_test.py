import os
from pathlib import Path
from dotenv import load_dotenv

# Load env variables
load_dotenv(Path(r"C:\Users\Rahul\Desktop\Kea Data\src\.env"))

from core.config import get_settings
from cli.ask import QueryPipeline
import json

def run():
    root = Path(r"C:\Users\Rahul\Desktop\Kea Data\src")
    output_dir = root / "output"
    
    settings = get_settings()
    pipeline = QueryPipeline.build(settings, output_dir)
    
    question = "How many non-cancelled orders were placed through each sales channel, what was the average basket value, and exclude orders that did not eventually have a successful payment?"
    
    print("\n=== 1. RETRIEVAL ===")
    retrieval = pipeline.retriever.retrieve(question)
    print("Dataset:", retrieval.dataset)
    print("Tables:", [t.table_id for t in retrieval.tables])
    
    print("\n=== 2. CONTEXT ===")
    context = pipeline.context_builder.build(question, retrieval)
    print("Semantic Concepts available in context:", context.semantic_concepts.keys())
    
    print("\n=== 3. LOGICAL PLAN ===")
    plan_attempt = pipeline.planner.plan(question, context)
    if plan_attempt.parsed_plan:
        print(json.dumps(plan_attempt.parsed_plan.model_dump(mode='json'), indent=2))
    else:
        print("Parse failed:", plan_attempt.parse_error)
        
    print("\n=== 4. VALIDATION ===")
    if plan_attempt.validation:
        print("Valid:", plan_attempt.validation.valid)
        print("Errors:", plan_attempt.validation.errors)
        print("Warnings:", plan_attempt.validation.warnings)
        
    print("\n=== 5. GENERATED SQL ===")
    from sql.planner import resolve_generator_mode
    generator_mode = resolve_generator_mode(plan_attempt)
    result = pipeline.generator.generate(
        question=question,
        context=context,
        plan=plan_attempt.parsed_plan,
        validation=plan_attempt.validation,
        generator_mode=generator_mode,
        raw_planner_response=plan_attempt.raw_response,
        planner_error=plan_attempt.parse_error,
    )
    print(result.sql)

if __name__ == "__main__":
    run()
