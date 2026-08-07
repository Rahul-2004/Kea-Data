import unittest
import psycopg
from sql.executor import execute_read_only
from sql.sql_generator import SQLCandidate
from sql.sql_validator import SQLValidationResult, ContractValidationResult

class PostgresIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.db_url = "postgresql://reader@localhost:5432/kea_data"
        try:
            with psycopg.connect(self.db_url) as conn:
                pass
        except psycopg.OperationalError:
            self.skipTest(f"PostgreSQL not available at {self.db_url}")

    def test_successful_execution(self):
        # A simple query that doesn't need actual Kea Data tables to succeed, just pg execution.
        candidate = SQLCandidate(sql="SELECT 1 as val", status="generated", generator_mode="valid_plan")
        sql_val = SQLValidationResult(parsed=True, safe=True, schema_valid=True, relationship_valid=True)
        contract_val = ContractValidationResult(valid=True)
        
        result = execute_read_only(self.db_url, candidate, sql_val, contract_val, max_result_rows=10)
        
        self.assertFalse(result.blocked)
        self.assertEqual(result.rows, [{"val": 1}])
        self.assertIsNone(result.error)

    def test_blocked_due_to_invalid_contract(self):
        candidate = SQLCandidate(sql="SELECT 1 as val", status="generated", generator_mode="valid_plan")
        sql_val = SQLValidationResult(parsed=True, safe=True, schema_valid=True, relationship_valid=True)
        contract_val = ContractValidationResult(valid=False, violations=["Missing filter"])
        
        result = execute_read_only(self.db_url, candidate, sql_val, contract_val, max_result_rows=10)
        
        self.assertTrue(result.blocked)
        self.assertIn("contract violation", result.error.lower() if result.error else "")

    def test_statement_timeout(self):
        # A query designed to run long and hit the statement timeout
        candidate = SQLCandidate(sql="SELECT pg_sleep(2)", status="generated", generator_mode="valid_plan")
        sql_val = SQLValidationResult(parsed=True, safe=True, schema_valid=True, relationship_valid=True)
        contract_val = ContractValidationResult(valid=True)
        
        result = execute_read_only(self.db_url, candidate, sql_val, contract_val, statement_timeout_ms=100)
        
        self.assertFalse(result.blocked)
        self.assertIsNotNone(result.error)
        self.assertIn("canceling statement due to statement timeout", result.error.lower())

if __name__ == "__main__":
    unittest.main()
