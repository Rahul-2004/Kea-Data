import unittest
from sql.sql_validator import SQLValidator
from sql.context import SchemaContext, ContextEdge
from sql.context import ContextColumn as ColumnSchema, ContextTable as TableSchema

class FanoutGrainRegressionTests(unittest.TestCase):
    def setUp(self):
        self.context = SchemaContext(
            question="test",
            dataset="retail",
            candidate_table_ids=["retail.sales_orders", "retail.payments"],
            tables=[
                TableSchema(table_id="retail.sales_orders", columns=[
                    ColumnSchema(name="order_id", data_type="integer", nullable=True),
                    ColumnSchema(name="total_amount", data_type="numeric", nullable=True),
                ]),
                TableSchema(table_id="retail.payments", columns=[
                    ColumnSchema(name="payment_id", data_type="integer", nullable=True),
                    ColumnSchema(name="order_id", data_type="integer", nullable=True),
                    ColumnSchema(name="amount", data_type="numeric", nullable=True),
                ])
            ],
            foreign_key_graph=[
                ContextEdge(source_table="retail.payments", target_table="retail.sales_orders", source_columns=["order_id"], target_columns=["order_id"])
            ],
            semantic_concepts={}
        )
        self.validator = SQLValidator(self.context)

    def test_sum_triggers_fanout_rejection_across_1_n_join(self):
        sql = """
        SELECT SUM(sales_orders.total_amount) 
        FROM retail.sales_orders
        JOIN retail.payments ON sales_orders.order_id = payments.order_id
        """
        result = self.validator.validate(sql)
        self.assertFalse(result.relationship_valid)
        self.assertTrue(any("Unsafe fanout" in e for e in result.errors))

    def test_count_distinct_allowed_across_1_n_join(self):
        sql = """
        SELECT COUNT(DISTINCT sales_orders.order_id) 
        FROM retail.sales_orders
        JOIN retail.payments ON sales_orders.order_id = payments.order_id
        """
        result = self.validator.validate(sql)
        self.assertTrue(result.relationship_valid, f"Expected valid fanout, got errors: {result.errors}")
