import unittest
from pathlib import Path

from retrieval.retrieval import SchemaCatalog, SchemaRetriever


ROOT = Path(__file__).resolve().parents[1]


class FakeCollection:
    """A deterministic Chroma-shaped test double keyed by schema filter."""

    def __init__(self):
        self.calls = []
        self.results = {
            "retail": [
                ("kea_data.retail.shipments", 0.05),
                ("kea_data.retail.customers", 0.10),
            ],
            "logistics": [("kea_data.logistics.shipments", 0.45)],
            "university": [("kea_data.university.students", 0.50)],
        }

    def query(self, **kwargs):
        self.calls.append(kwargs)
        items = self.results[kwargs["where"]["schema"]]
        return {
            "ids": [[item[0] for item in items]],
            "distances": [[item[1] for item in items]],
            "metadatas": [[{"schema": kwargs["where"]["schema"]} for _ in items]],
        }


class SchemaRetrieverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = SchemaCatalog.load(ROOT / "output")

    def make_retriever(self):
        collection = FakeCollection()
        return SchemaRetriever(collection, self.catalog, mode='legacy', candidate_count=5), collection

    def test_routes_then_returns_a_connected_retail_subgraph_with_sales_order_bridge(self):
        retriever, collection = self.make_retriever()

        result = retriever.retrieve("Which retail customers have cancelled shipping orders?")

        self.assertTrue(result.answerability.answerable)
        self.assertEqual(result.dataset, "retail")
        self.assertIn("kea_data.retail.customers", result.table_ids)
        self.assertIn("kea_data.retail.shipments", result.table_ids)
        self.assertIn("kea_data.retail.sales_orders", result.table_ids)
        self.assertTrue(next(table for table in result.tables if table.table_id.endswith("sales_orders")).is_bridge)
        self.assertEqual({call["where"]["schema"] for call in collection.calls}, {"retail", "logistics", "university"})
        self.assertTrue(all(call["where"] for call in collection.calls))
        self.assertTrue(any(edge.source.endswith("shipments") and edge.target.endswith("sales_orders") for edge in result.edges))
        self.assertTrue(any(edge.source.endswith("sales_orders") and edge.target.endswith("customers") for edge in result.edges))
        self.assertEqual(len(result.table_ids), 3)

    def test_abstains_when_only_a_vector_neighbor_exists(self):
        retriever, _ = self.make_retriever()

        result = retriever.retrieve("Which astronauts teleported to Mars?")

        self.assertFalse(result.answerability.answerable)
        self.assertEqual(result.tables, [])
        self.assertIn("schema", result.answerability.reason.lower())


if __name__ == "__main__":
    unittest.main()
