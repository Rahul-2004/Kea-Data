import unittest
from sql.planner import LogicalPlanner, PlannerArtifact
from sql.plan_models import LogicalPlan
from sql.context import SchemaContext
from cli.ask import QueryPipeline
import json
import sys
import io

class FakeProvider:
    def __init__(self, responses):
        self.responses = responses
        self.call_count = 0
    def generate(self, question, context, errors=None):
        resp = self.responses[self.call_count]
        self.call_count += 1
        if isinstance(resp, Exception):
            raise resp
        return resp

class MockValidator:
    def validate(self, plan, context):
        from sql.plan_models import PlanValidationResult
        return PlanValidationResult(valid=True)

class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.context = SchemaContext(question="q", dataset="d", candidate_table_ids=[], tables=[], foreign_key_graph=[])
        self.valid_plan = '{"dataset": "d", "required_tables": ["t"]}'
        self.invalid_plan = '{"dataset": "d"}' # missing required_tables
    
    def test_initial_parse_succeeds(self):
        planner = LogicalPlanner(FakeProvider([self.valid_plan]), validator=MockValidator())
        artifact = planner.plan("q", self.context)
        self.assertIsNotNone(artifact.parsed_plan)
        self.assertFalse(artifact.repair_attempted)
        self.assertIsNone(artifact.parse_error)

    def test_initial_parse_fails_repair_succeeds(self):
        planner = LogicalPlanner(FakeProvider(["{bad json", self.valid_plan]), validator=MockValidator())
        artifact = planner.plan("q", self.context)
        self.assertIsNotNone(artifact.parsed_plan)
        self.assertTrue(artifact.repair_attempted)
        self.assertEqual(artifact.original_raw_response, "{bad json")

    def test_both_parse_attempts_fail(self):
        planner = LogicalPlanner(FakeProvider(["{bad json1", "{bad json2"]), validator=MockValidator())
        artifact = planner.plan("q", self.context)
        self.assertIsNone(artifact.parsed_plan)
        self.assertTrue(artifact.repair_attempted)
        self.assertIsNotNone(artifact.parse_error)
        self.assertEqual(artifact.original_raw_response, "{bad json1")

    def test_repair_is_unavailable(self):
        planner = LogicalPlanner(FakeProvider(["{bad json1", Exception("API error")]), validator=MockValidator())
        artifact = planner.plan("q", self.context)
        self.assertIsNone(artifact.parsed_plan)
        self.assertTrue(artifact.repair_attempted)
        self.assertIn("API error", artifact.parse_error)

class FakeSQLProvider:
    def generate(self, rendered_prompt: str) -> dict:
        return {
            "sql": "SELECT 1",
            "cited_tables": [],
            "cited_columns": [],
            "generator_mode": "test",
        }

class PipelineTests(unittest.TestCase):
    def test_sql_generation_after_parse_failure(self):
        from sql.sql_generator import SQLGenerator
        from sql.planner import resolve_generator_mode, PlannerArtifact
        generator = SQLGenerator(FakeSQLProvider())
        artifact = PlannerArtifact(raw_response="{bad", parse_error="bad json")
        mode = resolve_generator_mode(artifact)
        self.assertEqual(mode, "parse_failure_recovery")
        result = generator.generate(
            question="q", 
            context=SchemaContext(question="q", dataset="d", candidate_table_ids=[], tables=[], foreign_key_graph=[]),
            plan=artifact.parsed_plan,
            validation=artifact.validation,
            generator_mode=mode,
            raw_planner_response=artifact.raw_response,
            planner_error=artifact.parse_error
        )
        self.assertEqual(result.generator_mode, "parse_failure_recovery")

    def test_invalid_parsed_plan(self):
        from sql.sql_generator import SQLGenerator
        from sql.planner import resolve_generator_mode, PlannerArtifact
        from sql.plan_models import PlanValidationResult
        generator = SQLGenerator(FakeSQLProvider())
        plan = LogicalPlan(dataset="d", required_tables=["t"])
        artifact = PlannerArtifact(raw_response="{}", parsed_plan=plan, validation=PlanValidationResult(valid=False, errors=["err"]))
        mode = resolve_generator_mode(artifact)
        self.assertEqual(mode, "invalid_plan_recovery")
        result = generator.generate(
            question="q", 
            context=SchemaContext(question="q", dataset="d", candidate_table_ids=[], tables=[], foreign_key_graph=[]),
            plan=artifact.parsed_plan,
            validation=artifact.validation,
            generator_mode=mode,
            raw_planner_response=artifact.raw_response,
            planner_error=artifact.parse_error
        )
        self.assertEqual(result.generator_mode, "invalid_plan_recovery")

class CLIRegressionTest(unittest.TestCase):
    def test_cli_does_not_print_pipeline_error(self):
        from cli.ask import QueryPipeline
        from unittest.mock import Mock
        import io
        import sys
        
        pipeline = Mock()
        pipeline.retriever.retrieve.return_value = Mock(answerability=Mock(answerable=True), dataset="d", tables=[], table_ids=[])
        pipeline.context_builder.build.return_value = SchemaContext(question="q", dataset="d", candidate_table_ids=[], tables=[], foreign_key_graph=[])
        
        # mock planner to return a parse failure
        from sql.planner import PlannerArtifact
        artifact = PlannerArtifact(raw_response="{bad", parse_error="bad json")
        pipeline.planner.plan.return_value = artifact
        
        pipeline.generator = Mock()
        pipeline.generator.generate.return_value = Mock(sql="SELECT 1", generator_mode="parse_failure_recovery", cited_tables=[], cited_columns=[])
        
        # Create an actual QueryPipeline instance but replace its components
        from core.config import Settings
        qp = QueryPipeline(
            settings=Settings(database_url="sqlite:///:memory:", mistral_api_key="fake"),
            retriever=pipeline.retriever,
            context_builder=pipeline.context_builder,
            planner=pipeline.planner,
            generator=pipeline.generator
        )
        
        captured = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = captured
        try:
            qp.ask("test query")
        finally:
            sys.stdout = old_stdout
            
        output = captured.getvalue()
        self.assertIn("Planner status: parse_failed", output)
        self.assertNotIn("Pipeline error", output)

if __name__ == "__main__":
    unittest.main()
