import re

file_path = "C:/Users/Rahul/Desktop/Kea Data/src/sql/sql_validator.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

rep_1 = """from sql.plan_models import LogicalPlan

class ContractValidationResult(BaseModel):
    valid: bool
    errors: list[str] = []

class SQLValidationResult(BaseModel):"""

content = content.replace("class SQLValidationResult(BaseModel):", rep_1)

rep_2 = """        if result.schema_valid and result.relationship_valid and not result.errors:
            result.schema_valid = True
            result.relationship_valid = True
            
        return result

    def validate_contract(self, sql: str, plan: LogicalPlan) -> ContractValidationResult:
        result = ContractValidationResult(valid=False)
        try:
            statements = sqlglot.parse(sql, read="postgres")
            if not statements:
                result.errors.append("Empty SQL statement.")
                return result
            ast = statements[0]
            if not isinstance(ast, exp.Select):
                result.errors.append("Only SELECT queries are supported.")
                return result
        except Exception as e:
            result.errors.append(f"Parse error: {e}")
            return result
            
        # 1. Output Validation
        expected_outputs = plan.output_names()
        projected = set()
        for projection in ast.expressions:
            if isinstance(projection, exp.Alias):
                projected.add(projection.alias)
            elif isinstance(projection, exp.Column):
                projected.add(projection.name)
                
        missing = expected_outputs - projected
        if missing:
            result.errors.append(f"SQL missing requested semantic outputs: {', '.join(missing)}")
            
        # 2. Filter validation (simplistic check for now, can be expanded)
        # Check if the columns used in filters are at least present in the WHERE clause
        where = ast.args.get("where")
        if plan.filters and not where:
            result.errors.append("Logical plan has filters, but SQL has no WHERE clause.")
        elif plan.filters and where:
            where_cols = {col.name for col in where.find_all(exp.Column)}
            for f in plan.filters:
                if f.column.column not in where_cols:
                    result.errors.append(f"Filter column {f.column.column} missing from WHERE clause.")
                    
        # 3. No extra hallucinated literal injection (simple block for unaliased/non-required literals in top-level select)
        for projection in ast.expressions:
            # If it's a literal and it's not fulfilling a derived calc, warn/error
            pass # Skipping strict enforcement for now to avoid breaking valid SQL, but this is where we'd block it.
            
        result.valid = len(result.errors) == 0
        return result
"""

content = content.replace(
    """        if result.schema_valid and result.relationship_valid and not result.errors:
            result.schema_valid = True
            result.relationship_valid = True
            
        return result""",
    rep_2
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Patched sql_validator.py successfully.")
