import sqlglot
import sqlglot.expressions as exp
from pydantic import BaseModel
from typing import Set, Dict, List, Tuple
from sql.context import SchemaContext

from sql.plan_models import LogicalPlan

class ContractValidationResult(BaseModel):
    valid: bool
    errors: list[str] = []

class SQLValidationResult(BaseModel):
    parsed: bool
    safe: bool
    schema_valid: bool
    relationship_valid: bool
    errors: list[str] = []
    warnings: list[str] = []
    referenced_tables: list[str] = []
    referenced_columns: list[str] = []

class SQLValidator:
    def __init__(self, context: SchemaContext):
        self.context = context
        self.payload = context.to_planner_payload()
        
        self.allowed_tables: Set[str] = set()
        self.table_columns: Dict[str, Set[str]] = {}
        
        for t in self.payload["tables"]:
            parts = t["table_id"].split(".")
            if len(parts) >= 2:
                sql_name = f"{parts[-2]}.{parts[-1]}"
                self.allowed_tables.add(sql_name)
                self.table_columns[sql_name] = {c["name"] for c in t["columns"]}
                
        self.allowed_relationships: Set[Tuple[str, str]] = set()
        for edge in self.payload["foreign_key_graph"]:
            parts_source = edge["source_table"].split(".")
            parts_target = edge["target_table"].split(".")
            if len(parts_source) >= 2 and len(parts_target) >= 2:
                src = f"{parts_source[-2]}.{parts_source[-1]}"
                tgt = f"{parts_target[-2]}.{parts_target[-1]}"
                self.allowed_relationships.add((src, tgt))
                self.allowed_relationships.add((tgt, src)) # undirected graph conceptually for joins

    def validate(self, sql: str) -> SQLValidationResult:
        result = SQLValidationResult(
            parsed=False, safe=False, schema_valid=False, relationship_valid=False
        )
        if not sql:
            result.errors.append("SQL is empty.")
            return result
            
        try:
            statements = sqlglot.parse(sql, read="postgres")
        except Exception as e:
            result.errors.append(f"Parse error: {e}")
            return result
            
        if not statements:
            result.errors.append("No SQL statement found.")
            return result
            
        if len(statements) > 1:
            result.errors.append("Only a single SQL statement is allowed.")
            return result
            
        ast = statements[0]
        result.parsed = True
        
        if not isinstance(ast, exp.Select):
            result.errors.append("Statement must be a SELECT query.")
            return result
            
        result.safe = True
        
        # Collect CTE names
        ctes: Set[str] = set()
        if ast.args.get("with"):
            for cte in ast.args["with"].expressions:
                ctes.add(cte.alias)
                
        alias_map: Dict[str, str] = {}
        real_tables_in_query: Set[str] = set()
        
        for table in ast.find_all(exp.Table):
            table_name = table.name
            if table.db:
                table_name = f"{table.db}.{table.name}"
            
            if table_name in ctes:
                continue
                
            alias = table.alias or table.name
            alias_map[alias] = table_name
            real_tables_in_query.add(table_name)
            
            if table_name not in self.allowed_tables:
                result.errors.append(f"Table {table_name} is not present in the authorized schema context")
            else:
                result.referenced_tables.append(table_name)
                
        result.referenced_tables = list(set(result.referenced_tables))
        
        for col in ast.find_all(exp.Column):
            col_name = col.name
            # If the column is an unaliased star, we skip column checks for it
            if col_name == "*":
                continue
                
            col_table_alias = col.table
            
            if col_table_alias:
                # Could be a CTE or a real table
                mapped_table = alias_map.get(col_table_alias)
                if not mapped_table and col_table_alias in ctes:
                    continue # CTE ref, skip validation
                if not mapped_table:
                    # Maybe it's referring to an unresolved alias, handled below or already erred
                    continue
                
                if mapped_table in self.allowed_tables:
                    if col_name not in self.table_columns[mapped_table]:
                        result.errors.append(f"Unknown column {mapped_table}.{col_name}")
                    else:
                        result.referenced_columns.append(f"{mapped_table}.{col_name}")
            else:
                # Unqualified column
                possible_tables = []
                for rt in real_tables_in_query:
                    if rt in self.table_columns and col_name in self.table_columns[rt]:
                        possible_tables.append(rt)
                        
                if len(possible_tables) == 1:
                    result.referenced_columns.append(f"{possible_tables[0]}.{col_name}")
                elif len(possible_tables) > 1:
                    result.errors.append(f"Ambiguous column {col_name} (found in {', '.join(possible_tables)})")
                else:
                    result.errors.append(f"Unknown column {col_name} (no visible table contains it)")

        result.referenced_columns = list(set(result.referenced_columns))
        
        # Check joins
        for join in ast.find_all(exp.Join):
            # A join has 'this' which is the table being joined.
            # And 'on' which is the condition.
            if not join.args.get("on"):
                if join.kind == "CROSS" or join.kind == "NATURAL":
                    result.errors.append(f"Unsupported join type: {join.kind}")
                else:
                    result.errors.append("Join is missing ON predicate.")
                continue
                
            join_table_ast = join.this
            if not isinstance(join_table_ast, exp.Table):
                continue
                
            join_table_name = join_table_ast.name
            if join_table_ast.db:
                join_table_name = f"{join_table_ast.db}.{join_table_ast.name}"
                
            if join_table_name in ctes:
                continue
                
            # To validate FK, we need to find what it's joining TO.
            # Look at the ON condition for equality between columns.
            on_ast = join.args.get("on")
            if on_ast:
                eqs = on_ast.find_all(exp.EQ)
                for eq in eqs:
                    left, right = eq.this, eq.expression
                    if isinstance(left, exp.Column) and isinstance(right, exp.Column):
                        l_alias = left.table
                        r_alias = right.table
                        
                        l_table = alias_map.get(l_alias) if l_alias else None
                        r_table = alias_map.get(r_alias) if r_alias else None
                        
                        if l_table and r_table and l_table != r_table:
                            if l_table not in self.allowed_tables or r_table not in self.allowed_tables:
                                continue
                            if (l_table, r_table) not in self.allowed_relationships:
                                result.errors.append(f"Unauthorized join between {l_table} and {r_table}")

        result.schema_valid = len([e for e in result.errors if "Unknown" in e or "Ambiguous" in e or "Table" in e]) == 0
        result.relationship_valid = len([e for e in result.errors if "Unauthorized join" in e or "Unsupported join" in e or "missing ON" in e]) == 0
        
        if result.schema_valid and result.relationship_valid and not result.errors:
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

