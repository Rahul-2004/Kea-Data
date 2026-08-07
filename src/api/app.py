from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, List, Optional, Dict
import sys
from pathlib import Path

# Add project root to path so we can import existing modules
sys.path.append(str(Path(__file__).parent.parent))

from core.config import get_settings
from core.pipeline import CanonicalPipeline
from sql.planner import resolve_generator_mode
from sql.sql_validator import SQLValidator
from sql.executor import execute_read_only

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str

pipeline = None

@app.on_event("startup")
def startup_event():
    global pipeline
    # The output directory is typically in the project root
    output_dir = Path(__file__).parent.parent / "output"
    pipeline = CanonicalPipeline.build(get_settings(), output_dir)

@app.post("/api/query")
def query(request: QueryRequest):
    global pipeline
    question = request.question.strip()
    
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
        
    original_anchors = pipeline.retriever.max_graph_anchors
    try:
        for attempt, anchors in enumerate([original_anchors, 8]):
            pipeline.retriever.max_graph_anchors = anchors
            
            retrieval = pipeline.retriever.retrieve(question)
            if not retrieval.answerability.answerable:
                return {
                    "status": "unresolved",
                    "question": question,
                    "reason": retrieval.answerability.reason,
                }
                
            context = pipeline.context_builder.build(question, retrieval)
            plan_attempt = pipeline.planner.plan(question, context)
            
            generator_mode = resolve_generator_mode(plan_attempt)
            
            if generator_mode == "blocked_semantic_fatal":
                errors = []
                if plan_attempt.validation:
                    errors = plan_attempt.validation.semantic_fatal_errors
                if attempt == 0:
                    continue
                return {
                    "status": "blocked",
                    "question": question,
                    "reason": "Execution blocked due to semantic-fatal plan errors.",
                    "validationMessages": errors
                }
                
            result = pipeline.generator.generate(
                question=question,
                context=context,
                plan=plan_attempt.parsed_plan,
                validation=plan_attempt.validation,
                generator_mode=generator_mode,
                raw_planner_response=plan_attempt.raw_response,
                planner_error=plan_attempt.parse_error,
            )
            
            validator = SQLValidator(context)
            sql_validation = validator.validate(result.sql or "")
            contract_validation = validator.validate_contract(result.sql or "", plan_attempt.parsed_plan)
            
            try:
                execution = execute_read_only(
                    pipeline.settings.database_url,
                    candidate=result,
                    validation=sql_validation,
                    contract_validation=contract_validation,
                    statement_timeout_ms=pipeline.settings.statement_timeout_ms,
                    max_result_rows=pipeline.settings.max_result_rows,
                )
            except Exception as exc:
                return {
                    "status": "error",
                    "question": question,
                    "reason": f"Execution error: {exc}"
                }
                
            if execution.blocked:
                return {
                    "status": "blocked",
                    "question": question,
                    "reason": execution.blocked_reason,
                    "validationMessages": []
                }
                
            if execution.database_error:
                return {
                    "status": "error",
                    "question": question,
                    "reason": execution.database_error
                }
                
            validation_diagnostics = []
            if plan_attempt.validation:
                validation_diagnostics.extend(plan_attempt.validation.errors)
                validation_diagnostics.extend(plan_attempt.validation.warnings)
            if sql_validation:
                validation_diagnostics.extend(sql_validation.errors)
                
            return {
                "status": "success",
                "question": question,
                "dataset": retrieval.dataset,
                "tables": [c.table_id for c in retrieval.tables],
                "sql": result.sql,
                "rows": execution.rows,
                "columns": execution.columns,
                "generator_mode": result.generator_mode,
                "cited_tables": result.cited_tables,
                "cited_columns": result.cited_columns,
                "validationMessages": validation_diagnostics,
                "answer": None
            }
            
    finally:
        pipeline.retriever.max_graph_anchors = original_anchors
