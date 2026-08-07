import json
from pathlib import Path
from sql.context import SchemaContext, SchemaContextBuilder
from sql.sql_validator import SQLValidator
from pydantic import BaseModel

class DummyTable(BaseModel):
    table_id: str
    columns: list[dict]
    
class DummyEdge(BaseModel):
    source_table: str
    target_table: str

class DummyPayload(BaseModel):
    tables: list[dict]
    foreign_key_graph: list[dict]

class MockContext(SchemaContext):
    def to_planner_payload(self) -> dict:
        return {
            "tables": [
                {"table_id": "kea_data.retail.products", "columns": [{"name": "product_id"}, {"name": "brand"}, {"name": "category_id"}, {"name": "unit_cost"}]},
                {"table_id": "kea_data.retail.order_items", "columns": [{"name": "order_item_id"}, {"name": "order_id"}, {"name": "product_id"}, {"name": "quantity"}, {"name": "unit_price"}, {"name": "discount_amount"}, {"name": "line_total"}]},
                {"table_id": "kea_data.retail.sales_orders", "columns": [{"name": "order_id"}, {"name": "status"}]},
                {"table_id": "kea_data.retail.payments", "columns": [{"name": "payment_id"}, {"name": "order_id"}, {"name": "status"}]}
            ],
            "foreign_key_graph": [
                {"source_table": "kea_data.retail.order_items", "target_table": "kea_data.retail.products"},
                {"source_table": "kea_data.retail.order_items", "target_table": "kea_data.retail.sales_orders"},
                {"source_table": "kea_data.retail.payments", "target_table": "kea_data.retail.sales_orders"}
            ]
        }

def run_tests():
    # Context definition from above
    ctx = MockContext(
        dataset="retail",
        question="test",
        schemas=["retail"],
        tables=[],
        sample_values={},
        semantic_concepts={},
        candidate_table_ids=[],
        foreign_key_graph=[]
    )
    
    validator = SQLValidator(ctx)
    
    tests = [
        ("Test 1: Invented brand column", "SELECT p.brand_name FROM retail.products AS p;", False),
        ("Test 2: Invented brands table", "SELECT b.brand_name FROM retail.brands AS b;", False),
        ("Test 3: Invented revenue and COGS", "SELECT brand, SUM(revenue), SUM(cogs) FROM retail.sales_orders GROUP BY brand;", False),
        ("Test 4: Valid discount query", "SELECT p.brand, SUM(oi.discount_amount), AVG(oi.unit_price) FROM retail.products p JOIN retail.order_items oi ON p.product_id = oi.product_id GROUP BY p.brand;", True),
        ("Test 6: Alias resolution", "SELECT p.brand FROM retail.products AS p;", True),
        ("Test 7: Unqualified ambiguous column", "SELECT status FROM retail.sales_orders AS so JOIN retail.payments AS p ON so.order_id = p.order_id;", False),
        ("Test 8: Invalid FK join", "SELECT p.brand FROM retail.products AS p JOIN retail.sales_orders AS so ON p.product_id = so.order_id;", False)
    ]
    
    for name, sql, expected_valid in tests:
        res = validator.validate(sql)
        valid = res.schema_valid and res.relationship_valid and not res.errors
        print(f"--- {name} ---")
        print(f"SQL: {sql}")
        print(f"Expected Valid: {expected_valid}")
        print(f"Actual Valid: {valid}")
        if res.errors:
            for e in res.errors:
                print(f"Error: {e}")
        print()

if __name__ == "__main__":
    run_tests()
