import unittest
from unittest.mock import Mock, patch
from sql.planner import LogicalPlanner, PlannerArtifact, resolve_generator_mode
from sql.plan_models import LogicalPlan
from sql.plan_validator import PlanValidationResult
from sql.context import SchemaContext

class PlannerRecoveryContainmentTests(unittest.TestCase):
    def setUp(self):
        self.context = Mock(spec=SchemaContext)
        self.context.dataset = "retail"
        
        # We need a mock provider
        self.provider = Mock()
        self.planner = LogicalPlanner(provider=self.provider, validator=Mock())
        self.planner.context = self.context

    def test_semantic_fatal_blocks_recovery(self):
        # A plan that parses but has a fatal semantic error
        validation_result = PlanValidationResult(
            valid=False,
            errors=["Column not found"],
            semantic_fatal_errors=["Missing bridge table: retail.order_items."]
        )
        plan = LogicalPlan.model_validate({"dataset": "retail", "required_tables": ["retail.sales"]})
        artifact = PlannerArtifact(parsed_plan=plan, validation=validation_result, raw_response="{}")
        
        # The resolution should be blocked_semantic_fatal
        mode = resolve_generator_mode(artifact)
        self.assertEqual(mode, "blocked_semantic_fatal")

    def test_unsafe_fanout_blocks_recovery(self):
        # An unsafe fanout should also be considered semantic fatal
        validation_result = PlanValidationResult(
            valid=False,
            errors=["Fanout detected"],
            semantic_fatal_errors=["Unsafe fanout detected across 1:N join."]
        )
        plan = LogicalPlan.model_validate({"dataset": "retail", "required_tables": ["retail.sales"]})
        artifact = PlannerArtifact(parsed_plan=plan, validation=validation_result, raw_response="{}")
        
        mode = resolve_generator_mode(artifact)
        self.assertEqual(mode, "blocked_semantic_fatal")

    def test_malformed_json_triggers_parse_failure_recovery(self):
        self.provider.generate.return_value = "invalid json"
        
        result = self.planner.plan("test", self.context)
        self.assertEqual(result.parse_error, "Expecting value: line 1 column 1 (char 0)")

if __name__ == "__main__":
    unittest.main()
