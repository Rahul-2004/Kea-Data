from sql.plan_validator import LogicalPlanValidator
from sql.plan_models import LogicalPlan
from sql.context import SchemaContext, ContextEdge, ContextTable, ContextColumn, SEMANTIC_CONCEPTS
import json

context = SchemaContext(
    question="Test question",
    dataset="retail",
    candidate_table_ids=["retail.sales_orders", "retail.payments"],
    tables=[
        ContextTable(
            table_id="retail.sales_orders",
            columns=[
                ContextColumn(name="status", data_type="text", nullable=False, sample_values=["placed", "processing", "shipped", "delivered", "cancelled"])
            ]
        ),
        ContextTable(
            table_id="retail.payments",
            columns=[
                ContextColumn(name="status", data_type="text", nullable=False, sample_values=["pending", "succeeded", "failed", "refunded"])
            ]
        )
    ],
    foreign_key_graph=[
        ContextEdge(
            source_table="retail.payments",
            target_table="retail.sales_orders",
            source_columns=["order_id"],
            target_columns=["order_id"]
        )
    ],
    semantic_concepts=SEMANTIC_CONCEPTS
)

validator = LogicalPlanValidator()

def run_test(name, filters, extra_plan_args={}):
    print(f"--- {name} ---")
    plan_dict = {
        "dataset": "retail",
        "required_tables": ["retail.sales_orders", "retail.payments"],
        "join_path": [{
            "source_table": "retail.payments",
            "target_table": "retail.sales_orders",
            "source_columns": ["order_id"],
            "target_columns": ["order_id"]
        }],
        "filters": filters
    }
    plan_dict.update(extra_plan_args)
    try:
        plan = LogicalPlan(**plan_dict)
        res = validator.validate(plan, context)
        print("Valid:", res.valid)
        print("Errors:", res.errors)
        print("Warnings:", res.warnings)
    except Exception as e:
        print("Pydantic Error:", e)
    print()

run_test("Test A: Correct bindings", [
    {
      "column": {"table": "retail.sales_orders", "column": "status"},
      "concept": "order_status",
      "operator": "!=",
      "values": ["cancelled"]
    },
    {
      "column": {"table": "retail.payments", "column": "status"},
      "concept": "payment_status",
      "operator": "=",
      "values": ["succeeded"]
    }
])

run_test("Test B: Payment concept on order status", [
    {
      "column": {"table": "retail.sales_orders", "column": "status"},
      "concept": "payment_status",
      "operator": "=",
      "values": ["failed"]
    }
])

run_test("Test C: Order concept on payment status", [
    {
      "column": {"table": "retail.payments", "column": "status"},
      "concept": "order_status",
      "operator": "=",
      "values": ["cancelled"]
    }
])

run_test("Test D: Unqualified status with no concept", [
    {
      "column": {"table": "retail.payments", "column": "status"},
      "operator": "=",
      "values": ["failed"]
    }
])

run_test("Test E: Missing payment table", [
    {
      "column": {"table": "retail.payments", "column": "status"},
      "concept": "payment_status",
      "operator": "=",
      "values": ["succeeded"]
    }
], {"required_tables": ["retail.sales_orders"], "join_path": []})
