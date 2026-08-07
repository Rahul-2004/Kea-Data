import unittest
from sql.context import ContextColumn, ContextEdge, ContextTable, SchemaContext
from sql.plan_models import LogicalPlan
from sql.plan_validator import LogicalPlanValidator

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

class LogicalPlanModelTests(unittest.TestCase):
    def test_valid_aggregate(self):
        plan = LogicalPlan.model_validate({
            "dataset": "retail",
            "required_tables": [SALES],
            "aggregations": [{"output_name": "total_sales", "function": "count", "column": ref(SALES, "order_id")}]
        })
        self.assertEqual(len(plan.aggregations), 1)

    def test_valid_derived(self):
        plan = LogicalPlan.model_validate({
            "dataset": "retail",
            "required_tables": [SALES],
            "aggregations": [{"output_name": "total_sales", "function": "count", "column": ref(SALES, "order_id")}],
            "derived_calculations": [{
                "output_name": "sales_ratio",
                "kind": "expression",
                "expression": {"operator": "ratio", "left": "total_sales", "right": "total_sales"},
                "dependencies": ["total_sales"],
                "description": "ratio of sales to sales"
            }]
        })
        self.assertEqual(len(plan.derived_calculations), 1)

    def test_missing_definitions(self):
        from pydantic import ValidationError
        with self.assertRaises(ValidationError):
            LogicalPlan.model_validate({
                "dataset": "retail",
            })

    def test_collisions(self):
        from pydantic import ValidationError
        with self.assertRaises(ValidationError):
            LogicalPlan.model_validate({
                "dataset": "retail",
                "required_tables": [SALES],
                "selected_fields": [{"name": "total_sales", "kind": "column", "column": ref(SALES, "order_id")}],
                "aggregations": [{"output_name": "total_sales", "function": "count", "column": ref(SALES, "order_id")}]
            })

    def test_wrong_types(self):
        from pydantic import ValidationError
        with self.assertRaises(ValidationError):
            LogicalPlan.model_validate({
                "dataset": "retail",
                "required_tables": [SALES],
                "limit": "not_an_int"
            })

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
            "filters": [{"column": ref(SALES, "status"), "operator": "=", "values": ["delivered"], "concept": "order_status"}],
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
            "derived_calculations": [{"output_name": "rate", "kind": "expression", "description": "invalid incomplete ratio", "dependencies": ["bad_sum", "missing_dep"]}],
        })
        result = self.validator.validate(plan, self.context)
        self.assertFalse(result.valid)
        self.assertIn("Invalid column: retail.sales_orders.delivered_date.", result.errors)
        self.assertIn("Invalid aggregation: SUM requires numeric column, got retail.sales_orders.status (text).", result.errors)
        self.assertIn("Undefined dependency: rate references unknown missing_dep.", result.errors)

if __name__ == "__main__":
    unittest.main()
