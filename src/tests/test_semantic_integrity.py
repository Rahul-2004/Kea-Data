import unittest
from pathlib import Path
from semantic.registry import SemanticRegistry
from retrieval.retrieval import SchemaCatalog

ROOT = Path(__file__).resolve().parents[1]

class SemanticIntegrityTests(unittest.TestCase):
    def test_registry_defaults_validate_against_physical_schema(self):
        try:
            catalog = SchemaCatalog.load(ROOT / "output")
            registry = SemanticRegistry()
            registry.populate_defaults()
            registry.validate_bindings(catalog)
            self.assertGreater(len(registry.bindings), 0)
        except Exception as e:
            self.fail(f"Registry validation failed: {e}")

if __name__ == "__main__":
    unittest.main()
