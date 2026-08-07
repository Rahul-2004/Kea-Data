import sqlglot
import sqlglot.expressions as exp
from pydantic import BaseModel
from typing import Set, Dict, List, Tuple, Any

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

class QueryScope:
    def __init__(self, parent: 'QueryScope' = None):
        self.parent = parent
        self.physical_tables: Dict[str, str] = {}
        self.ctes: Dict[str, 'QueryScope'] = {}
        self.derived_relations: Dict[str, 'QueryScope'] = {}
        self.projection_aliases: Set[str] = set()

    def resolve_relation(self, name: str) -> str | None:
        if name in self.physical_tables:
            return self.physical_tables[name]
        if name in self.ctes:
            return "CTE"
        if name in self.derived_relations:
            return "DERIVED"
        if self.parent:
            return self.parent.resolve_relation(name)
        return None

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
        self.relationship_types: Dict[Tuple[str, str], str] = {}
        
        for edge in self.payload["foreign_key_graph"]:
            parts_source = edge["source_table"].split(".")
            parts_target = edge["target_table"].split(".")
            if len(parts_source) >= 2 and len(parts_target) >= 2:
                src = f"{parts_source[-2]}.{parts_source[-1]}"
                tgt = f"{parts_target[-2]}.{parts_target[-1]}"
                self.allowed_relationships.add((src, tgt))
                self.allowed_relationships.add((tgt, src))
                
                # Basic fanout knowledge
                # If foreign key is source -> target, target is 1, source is N
                self.relationship_types[(src, tgt)] = "N:1"
                self.relationship_types[(tgt, src)] = "1:N"

    def validate(self, sql: str, plan: LogicalPlan | None = None) -> SQLValidationResult:
        self.current_plan = plan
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
        
        global_scope = QueryScope()
        self._validate_ast(ast, global_scope, result)
        
        result.schema_valid = len([e for e in result.errors if "Unknown" in e or "Ambiguous" in e or "Table" in e or "relation" in e]) == 0
        result.relationship_valid = len([e for e in result.errors if "Unauthorized join" in e or "Unsupported join" in e or "missing ON" in e or "Unsafe fanout" in e]) == 0
        
        if result.schema_valid and result.relationship_valid and not result.errors:
            result.schema_valid = True
            result.relationship_valid = True
            
        result.referenced_tables = list(set(result.referenced_tables))
        result.referenced_columns = list(set(result.referenced_columns))
        return result

    def _validate_ast(self, ast: exp.Expression, current_scope: QueryScope, result: SQLValidationResult):
        if isinstance(ast, exp.Select):
            with_clause = ast.args.get("with") or ast.args.get("with_")
            if with_clause:
                for cte in with_clause.expressions:
                    cte_scope = QueryScope(parent=current_scope)
                    self._validate_ast(cte.this, cte_scope, result)
                    current_scope.ctes[cte.alias] = cte_scope
                
        if isinstance(ast, exp.Select):
            from_clause = ast.args.get("from") or ast.args.get("from_")
            if from_clause:
                self._register_table(from_clause.this, current_scope, result)
            
            for join in ast.find_all(exp.Join):
                self._register_table(join.this, current_scope, result)
                
            for join in ast.find_all(exp.Join):
                if not join.args.get("on") and join.kind not in ("CROSS", "NATURAL"):
                    if not join.args.get("using"):
                        result.errors.append("Join is missing ON predicate.")
                
                if join.args.get("on"):
                    on_ast = join.args.get("on")
                    eqs = on_ast.find_all(exp.EQ)
                    for eq in eqs:
                        left, right = eq.this, eq.expression
                        if isinstance(left, exp.Column) and isinstance(right, exp.Column):
                            l_table = current_scope.resolve_relation(left.table)
                            r_table = current_scope.resolve_relation(right.table)
                            
                            if l_table and r_table and l_table != r_table:
                                if l_table in self.allowed_tables and r_table in self.allowed_tables:
                                    if (l_table, r_table) not in self.allowed_relationships:
                                        result.errors.append(f"Unauthorized join between {l_table} and {r_table}")

            for projection in ast.expressions:
                if isinstance(projection, exp.Alias):
                    current_scope.projection_aliases.add(projection.alias)
                    self._validate_expression(projection.this, current_scope, result)
                else:
                    self._validate_expression(projection, current_scope, result)
                    
            for part in ["where", "group", "having", "order"]:
                node = ast.args.get(part)
                if node:
                    self._validate_expression(node, current_scope, result)

    def _register_table(self, table_ast: exp.Expression, scope: QueryScope, result: SQLValidationResult):
        if isinstance(table_ast, exp.Table):
            table_name = table_ast.name
            if table_ast.db:
                table_name = f"{table_ast.db}.{table_ast.name}"
                
            resolved = scope.resolve_relation(table_name)
            alias = table_ast.alias or table_name
            
            if resolved:
                scope.physical_tables[alias] = resolved
            else:
                if table_name in self.allowed_tables:
                    scope.physical_tables[alias] = table_name
                    if not table_ast.alias and table_ast.db:
                        base_name = table_ast.name
                        if base_name not in scope.physical_tables:
                            scope.physical_tables[base_name] = table_name
                    result.referenced_tables.append(table_name)
                else:
                    result.errors.append(f"Table {table_name} is not present in the authorized schema context and is not a visible local relation")
                    
        elif isinstance(table_ast, exp.Subquery):
            sub_scope = QueryScope(parent=scope)
            self._validate_ast(table_ast.this, sub_scope, result)
            alias = table_ast.alias
            if alias:
                scope.derived_relations[alias] = sub_scope

    def _validate_expression(self, expr: exp.Expression, scope: QueryScope, result: SQLValidationResult):
        if not expr:
            return
            
        if isinstance(expr, exp.Column):
            col_name = expr.name
            if col_name == "*":
                return
                
            table_alias = expr.table
            if table_alias:
                resolved = scope.resolve_relation(table_alias)
                if not resolved:
                    result.errors.append(f"Unknown table/alias {table_alias} for column {col_name}")
                elif resolved in ("CTE", "DERIVED"):
                    pass # Trust opaque sources
                elif resolved in self.allowed_tables:
                    if col_name not in self.table_columns[resolved]:
                        result.errors.append(f"Unknown column {resolved}.{col_name}")
                    else:
                        result.referenced_columns.append(f"{resolved}.{col_name}")
            else:
                if col_name in scope.projection_aliases:
                    return
                    
                possible_tables = set()
                has_opaque_source = bool(scope.ctes or scope.derived_relations)
                
                for alias, real_t in scope.physical_tables.items():
                    if real_t in self.allowed_tables and col_name in self.table_columns[real_t]:
                        possible_tables.add(real_t)
                
                possible_tables_list = list(possible_tables)
                if len(possible_tables_list) == 1:
                    result.referenced_columns.append(f"{possible_tables_list[0]}.{col_name}")
                elif len(possible_tables_list) > 1:
                    result.errors.append(f"Ambiguous column {col_name} (found in {', '.join(possible_tables_list)})")
                elif not has_opaque_source:
                    result.errors.append(f"Unknown column {col_name} (no visible table contains it)")
                    
        elif isinstance(expr, (exp.Select, exp.Subquery)):
            sub_scope = QueryScope(parent=scope)
            self._validate_ast(expr if isinstance(expr, exp.Select) else expr.this, sub_scope, result)
            
        elif isinstance(expr, exp.Func):
            for arg in expr.expressions:
                self._validate_expression(arg, scope, result)
                
            func_name = expr.sql_name().upper() if hasattr(expr, "sql_name") else expr.name.upper()
            if func_name in ("SUM", "AVG", "COUNT", "MIN", "MAX"):
                is_distinct = False
                if hasattr(expr, "args") and expr.args.get("distinct"):
                    is_distinct = True
                    
                if func_name == "COUNT" and is_distinct:
                    pass
                elif func_name == "SUM":
                    cols = list(expr.find_all(exp.Column))
                    if cols:
                        for col in cols:
                            table_alias = col.table
                            if not table_alias:
                                continue
                            resolved = scope.resolve_relation(table_alias)
                            if not resolved or resolved not in self.allowed_tables:
                                continue
                            
                            for join in self._find_joins_in_scope(scope):
                                if join.get("type") == "1:N" and join.get("source") == resolved:
                                    safe = False
                                    if hasattr(self, "current_plan") and self.current_plan:
                                        for agg in self.current_plan.aggregations:
                                            for d in agg.fanout_decisions:
                                                if d.edge_source_table == resolved and d.edge_target_table == join.get("target") and d.action != "reject":
                                                    safe = True
                                                    break
                                    if not safe:
                                        result.errors.append(f"Unsafe fanout: {resolved}.{col.name} is duplicated by 1:N join to {join.get('target')}")
                                    
        else:
            for v in expr.args.values():
                if isinstance(v, list):
                    for item in v:
                        if isinstance(item, exp.Expression):
                            self._validate_expression(item, scope, result)
                elif isinstance(v, exp.Expression):
                    self._validate_expression(v, scope, result)

    def _find_joins_in_scope(self, scope: QueryScope) -> List[Dict]:
        joins = []
        tables = list(set(scope.physical_tables.values()))
        for i in range(len(tables)):
            for j in range(i+1, len(tables)):
                t1, t2 = tables[i], tables[j]
                if t1 in self.allowed_tables and t2 in self.allowed_tables:
                    if (t1, t2) in self.relationship_types:
                        joins.append({"source": t1, "target": t2, "type": self.relationship_types[(t1, t2)]})
                    if (t2, t1) in self.relationship_types:
                        joins.append({"source": t2, "target": t1, "type": self.relationship_types[(t2, t1)]})
        return joins

    def validate_contract(self, sql: str, plan: LogicalPlan | None) -> ContractValidationResult:
        result = ContractValidationResult(valid=False)
        if plan is None:
            result.valid = True
            return result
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
            
        expected_outputs = plan.output_names()
        projected = set()
        
        main_query = ast
            
        for projection in main_query.expressions:
            if isinstance(projection, exp.Alias):
                projected.add(projection.alias)
            elif isinstance(projection, exp.Column):
                projected.add(projection.name)
                
        missing = expected_outputs - projected
        if missing:
            result.errors.append(f"SQL missing requested semantic outputs: {', '.join(missing)}")
            
        result.valid = len(result.errors) == 0
        return result
