import unittest
from sql.sql_validator import SQLValidator
from sql.context import SchemaContext, ContextEdge
from sql.context import ContextColumn as ColumnSchema, ContextTable as TableSchema

class SQLScopeRegressionTests(unittest.TestCase):
    def setUp(self):
        self.context = SchemaContext(
            question="test",
            dataset="retail",
            candidate_table_ids=["retail.sales_orders", "retail.payments"],
            tables=[
                TableSchema(table_id="retail.sales_orders", columns=[
                    ColumnSchema(name="order_id", data_type="integer", nullable=True),
                    ColumnSchema(name="total_amount", data_type="numeric", nullable=True),
                ])
            ],
            foreign_key_graph=[],
            semantic_concepts={}
        )
        self.validator = SQLValidator(self.context)

    def test_cte_projection_alias_is_not_treated_as_physical_table(self):
        sql = """
        WITH cte AS (
            SELECT order_id AS my_id FROM retail.sales_orders
        )
        SELECT my_id FROM cte
        """
        result = self.validator.validate(sql)
        self.assertTrue(result.schema_valid, f"Expected valid schema, got errors: {result.errors}")

    def test_derived_relation_alias_resolution(self):
        sql = """
        SELECT derived.my_id FROM (
            SELECT order_id AS my_id FROM retail.sales_orders
        ) AS derived
        """
        result = self.validator.validate(sql)
        self.assertTrue(result.schema_valid, f"Expected valid schema, got errors: {result.errors}")

    def test_unauthorized_physical_table_rejected(self):
        sql = """
        SELECT * FROM retail.unknown_table
        """
        result = self.validator.validate(sql)
        self.assertFalse(result.schema_valid)
        self.assertTrue(any("unknown_table" in e for e in result.errors))
