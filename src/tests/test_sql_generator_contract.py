from __future__ import annotations

import unittest

from schema_indexer.sql.context import ContextColumn, ContextTable, SchemaContext
from schema_indexer.sql.plan_models import LogicalPlan, PlanValidationResult
from schema_indexer.sql.sql_generator import SQLGenerator


class FakeProvider:
    def generate(self, rendered_prompt: str) -> dict:
        self.rendered_prompt = rendered_prompt
        return {
            "sql": "SELECT COUNT(*) AS delivered_orders FROM retail.sales_orders AS so WHERE so.status = 'delivered'",
            "cited_tables": ["retail.sales_orders"],
            "cited_columns": ["retail.sales_orders.status"],
            "generator_mode": "incorrect_model_label",
        }


class SQLGeneratorContractTests(unittest.TestCase):
    def test_return_contract_and_pipeline_mode(self) -> None:
        context = SchemaContext(
            question="How many delivered orders are there?",
            dataset="retail",
            candidate_table_ids=["kea_data.retail.sales_orders"],
            tables=[
                ContextTable(
                    table_id="kea_data.retail.sales_orders",
                    columns=[ContextColumn(name="status", data_type="text", nullable=False)],
                )
            ],
            foreign_key_graph=[],
        )
        provider = FakeProvider()
        result = SQLGenerator(provider).generate(
            question=context.question,
            context=context,
            plan=LogicalPlan(dataset="retail", required_tables=["kea_data.retail.sales_orders"]),
            validation=PlanValidationResult(valid=True),
        )

        self.assertEqual(result.generator_mode, "valid_plan")
        self.assertEqual(result.cited_tables, ["retail.sales_orders"])
        self.assertEqual(result.cited_columns, ["retail.sales_orders.status"])
        self.assertIn('"sql_name": "retail.sales_orders"', provider.rendered_prompt)


if __name__ == "__main__":
    unittest.main()
