import unittest

from schema_indexer.sql.context import ContextColumn, ContextEdge, ContextTable, SchemaContext
from schema_indexer.sql.plan_models import LogicalPlan
from schema_indexer.sql.plan_validator import LogicalPlanValidator


SALES = "kea_data.retail.sales_orders"
ITEMS = "kea_data.retail.order_items"
PRODUCTS = "kea_data.retail.products"


def ref(table: str, column: str) -> dict:
    return {"table": table, "column": column}


def context() -> SchemaContext:
    return SchemaContext(
        question="What are the top five brands by units sold in delivered orders?",
        dataset="retail",
        candidate_table_ids=[SALES, ITEMS, PRODUCTS],
        tables=[
            ContextTable(table_id=SALES, columns=[ContextColumn(name="order_id", data_type="bigint", nullable=False), ContextColumn(name="status", data_type="text", nullable=False, sample_values=["delivered", "cancelled"])]),
            ContextTable(table_id=ITEMS, columns=[ContextColumn(name="order_id", data_type="bigint", nullable=False), ContextColumn(name="product_id", data_type="bigint", nullable=False), ContextColumn(name="quantity", data_type="integer", nullable=False)]),
            ContextTable(table_id=PRODUCTS, columns=[ContextColumn(name="product_id", data_type="bigint", nullable=False), ContextColumn(name="brand", data_type="text", nullable=True)]),
        ],
        foreign_key_graph=[
            ContextEdge(source_table=ITEMS, target_table=SALES, source_columns=["order_id"], target_columns=["order_id"]),
            ContextEdge(source_table=ITEMS, target_table=PRODUCTS, source_columns=["product_id"], target_columns=["product_id"]),
        ],
    )


class LogicalPlanValidatorTests(unittest.TestCase):
    def setUp(self):
        self.context = context()
        self.validator = LogicalPlanValidator()

    def test_accepts_a_connected_aggregation_plan(self):
        plan = LogicalPlan.model_validate({
            "dataset": "retail",
            "required_tables": [SALES, ITEMS, PRODUCTS],
            "join_path": [
                {"source_table": ITEMS, "source_columns": ["order_id"], "target_table": SALES, "target_columns": ["order_id"]},
                {"source_table": ITEMS, "source_columns": ["product_id"], "target_table": PRODUCTS, "target_columns": ["product_id"]},
            ],
            "selected_fields": [{"name": "brand", "kind": "column", "column": ref(PRODUCTS, "brand")}],
            "filters": [{"column": ref(SALES, "status"), "operator": "=", "values": ["delivered"]}],
            "aggregations": [{"output_name": "units_sold", "function": "sum", "column": ref(ITEMS, "quantity")}],
            "group_by": [ref(PRODUCTS, "brand")],
            "order_by": [{"field": "units_sold", "direction": "desc"}],
            "limit": 5,
        })
        result = self.validator.validate(plan, self.context)
        self.assertTrue(result.valid, result.errors)

    def test_reports_missing_bridge_table(self):
        plan = LogicalPlan.model_validate({
            "dataset": "retail",
            "required_tables": [SALES, PRODUCTS],
            "selected_fields": [
                {"name": "status", "kind": "column", "column": ref(SALES, "status")},
                {"name": "brand", "kind": "column", "column": ref(PRODUCTS, "brand")},
            ],
        })
        result = self.validator.validate(plan, self.context)
        self.assertFalse(result.valid)
        self.assertIn("Missing bridge table: retail.order_items.", result.errors)

    def test_rejects_invalid_column_wrong_aggregation_and_undefined_ratio(self):
        plan = LogicalPlan.model_validate({
            "dataset": "retail",
            "required_tables": [SALES],
            "selected_fields": [{"name": "missing", "kind": "column", "column": ref(SALES, "delivered_date")}],
            "aggregations": [{"output_name": "bad_sum", "function": "sum", "column": ref(SALES, "status")}],
            "derived_calculations": [{"output_name": "rate", "kind": "ratio", "numerator": "bad_sum", "description": "invalid incomplete ratio"}],
        })
        result = self.validator.validate(plan, self.context)
        self.assertFalse(result.valid)
        self.assertIn("Invalid column: retail.sales_orders.delivered_date.", result.errors)
        self.assertIn("Invalid aggregation: SUM requires numeric column, got retail.sales_orders.status (text).", result.errors)
        self.assertIn("Undefined ratio: rate requires numerator and denominator.", result.errors)


if __name__ == "__main__":
    unittest.main()
