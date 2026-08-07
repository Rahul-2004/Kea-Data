import unittest
from semantic.registry import SemanticRegistry

class SemanticDependencyRegressionTests(unittest.TestCase):
    def setUp(self):
        self.registry = SemanticRegistry()
        self.registry.populate_defaults()

    def test_metric_dependencies_fetch_base_entity(self):
        metric = self.registry.get_metric("gross_margin")
        self.assertIsNotNone(metric)
        self.assertEqual(metric.base_entity, "sales_orders")
        self.assertIn("sales_revenue", metric.required_concepts)
        self.assertIn("product_cost", metric.required_concepts)
