"""Interactive CLI for retrieval, planning, and SQL generation.

The CLI generates SQL, executes it in a PostgreSQL read-only session, and prints
the returned rows before accepting the next question.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from core.config import Settings, get_settings
from services.embedder import MistralEmbeddingFunction
from retrieval.retrieval import SchemaCatalog, SchemaRetriever
from sql.context import SchemaContextBuilder
from sql.executor import execute_read_only
from sql.planner import LogicalPlanner, MistralPlanProvider
from sql.sql_generator import MistralSQLGeneratorProvider, SQLGenerator, SQLPromptTemplate
from database.vector_store import get_collection


QUIT_COMMANDS = {"q", "quit", "exit"}


@dataclass
class QueryPipeline:
    settings: Settings
    retriever: SchemaRetriever
    context_builder: SchemaContextBuilder
    planner: LogicalPlanner
    generator: SQLGenerator

    @classmethod
    def build(cls, settings: Settings, schema_output: Path) -> "QueryPipeline":
        if not settings.mistral_api_key:
            raise ValueError("mistral_api_key is required")
        api_key = settings.mistral_api_key.get_secret_value()
        embedder = MistralEmbeddingFunction(api_key, settings.mistral_minimum_interval_seconds)
        collection = get_collection(schema_output / "chroma_db", api_key, embedding_function=embedder)
        return cls(
            settings=settings,
            retriever=SchemaRetriever(
                collection,
                SchemaCatalog.load(schema_output),
                candidate_count=8,
                query_embedding_function=embedder,
            ),
            context_builder=SchemaContextBuilder(schema_output),
            planner=LogicalPlanner(MistralPlanProvider(api_key, settings.mistral_model)),
            generator=SQLGenerator(MistralSQLGeneratorProvider(api_key, settings.mistral_model), SQLPromptTemplate()),
        )

    def ask(self, question: str) -> None:
        print("\n1. Retrieving schema and connected graph...")
        retrieval = self.retriever.retrieve(question)
        if not retrieval.answerability.answerable:
            print(f"   Query rejected as unanswerable: {retrieval.answerability.reason}")
            return
        print(f"   Found dataset: {retrieval.dataset} with {len(retrieval.tables)} connected tables")

        print("\n2. Formulating logical plan...")
        context = self.context_builder.build(question, retrieval)
        plan_attempt = self.planner.plan(question, context)
        if plan_attempt.parse_error:
            print(f"   Planner status: parse_failed")
            
        elif plan_attempt.validation and plan_attempt.validation.valid:
            print("   Plan validated successfully.")
        else:
            print("   Plan has validation errors; SQL generation will use recovery mode.")
            if plan_attempt.validation:
                for error in plan_attempt.validation.errors:
                    print(f"   - {error}")

        print("\n3. Generating SQL...")
        from sql.planner import resolve_generator_mode
        generator_mode = resolve_generator_mode(plan_attempt)
        result = self.generator.generate(
            question=question,
            context=context,
            plan=plan_attempt.parsed_plan,
            validation=plan_attempt.validation,
            generator_mode=generator_mode,
            raw_planner_response=plan_attempt.raw_response,
            planner_error=plan_attempt.parse_error,
        )
        print("\n" + "=" * 50)
        print(f"GENERATED SQL ({result.generator_mode})")
        print("=" * 50)
        print(result.sql)
        print("=" * 50)
        print("Cited tables: " + (", ".join(result.cited_tables) or "none"))
        print("Cited columns: " + (", ".join(result.cited_columns) or "none"))

        print("\n4. Executing against PostgreSQL (read-only)...")
        from sql.sql_validator import SQLValidator
        validator = SQLValidator(context)
        sql_validation = validator.validate(result.sql or "")
        
        try:
            execution = execute_read_only(
                self.settings.database_url,
                candidate=result,
                validation=sql_validation,
                statement_timeout_ms=self.settings.statement_timeout_ms,
                max_result_rows=self.settings.max_result_rows,
            )
        except Exception as exc:
            print(f"   Execution error: {exc}")
            return

        if execution.blocked:
            print(f"   Execution blocked: {execution.blocked_reason}")
            return
            
        if execution.database_error:
            print(f"   Database execution error: {execution.database_error}")
            return

        if not execution.rows:
            print("   Query succeeded. No rows returned.")
            return
            
        print(f"   Query succeeded. Returning {len(execution.rows)} row(s).")
        for row in execution.rows:
            print(row)


def interactive_loop(pipeline: QueryPipeline) -> None:
    print("Schema SQL CLI ready. Ask a question, or type 'quit' to exit.")
    while True:
        try:
            question = input("\nQuestion> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        if not question:
            continue
        if question.casefold() in QUIT_COMMANDS:
            print("Goodbye.")
            return
        try:
            pipeline.ask(question)
        except Exception as exc:
            print(f"\nPipeline error: {exc}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate PostgreSQL from natural-language questions.")
    parser.add_argument("query", nargs="?", help="Optional one-off question; omit for interactive mode.")
    parser.add_argument("--schema-output", type=Path, default=Path("output"), help="Schema metadata directory")
    args = parser.parse_args()

    try:
        pipeline = QueryPipeline.build(get_settings(), args.schema_output)
    except Exception as exc:
        print(f"Error initialising query pipeline: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    if args.query:
        pipeline.ask(args.query)
    else:
        interactive_loop(pipeline)


if __name__ == "__main__":
    main()