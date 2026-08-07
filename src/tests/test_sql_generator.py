from __future__ import annotations

import unittest

from sql.context import ContextColumn, ContextTable, SchemaContext
from sql.plan_models import LogicalPlan, PlanValidationResult
from sql.sql_generator import SQLGenerator, SQLPromptTemplate


class SQLPromptTemplateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.context = SchemaContext(
            question="How many delivered orders are there?",
            dataset="retail",
            candidate_table_ids=["kea_data.retail.sales_orders"],
            tables=[
                ContextTable(
                    table_id="kea_data.retail.sales_orders",
                    columns=[ContextColumn(name="status", data_type="text", nullable=False, sample_values=["delivered"])],
                    primary_keys=["order_id"],
                )
            ],
            foreign_key_graph=[],
        )
        self.plan = LogicalPlan(dataset="retail", required_tables=["kea_data.retail.sales_orders"])

    def test_schema_payload_exposes_sql_name(self) -> None:
        payload = SQLPromptTemplate.schema_payload(self.context)
        self.assertEqual(payload["tables"][0]["sql_name"], "retail.sales_orders")

    def test_render_substitutes_the_current_question_inputs(self) -> None:
        rendered = SQLPromptTemplate().render(
            question=self.context.question,
            dataset=self.context.dataset,
            logical_plan={**self.plan.model_dump(mode="json"), "generator_mode": "valid_plan"},
            plan_validation={"valid": True, "errors": [], "warnings": []},
            schema_context=self.context,
        )
        self.assertNotIn("{{", rendered)
        self.assertIn('"sql_name": "retail.sales_orders"', rendered)
        self.assertIn("How many delivered orders are there?", rendered)


class SQLGeneratorModeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = LogicalPlan(dataset="retail", required_tables=["kea_data.retail.sales_orders"])

    def test_mode_for_each_planning_outcome(self) -> None:
        from sql.planner import resolve_generator_mode, PlannerArtifact
        self.assertEqual(resolve_generator_mode(PlannerArtifact(raw_response="", parsed_plan=self.plan, validation=PlanValidationResult(valid=True))), "valid_plan")
        self.assertEqual(resolve_generator_mode(PlannerArtifact(raw_response="", parsed_plan=self.plan, validation=PlanValidationResult(valid=False, errors=["bad join"]))), "invalid_plan_recovery")
        self.assertEqual(resolve_generator_mode(PlannerArtifact(raw_response="", parsed_plan=None, validation=None)), "parse_failure_recovery")


if __name__ == "__main__":
    unittest.main()
