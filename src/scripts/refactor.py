import re

# Refactor plan_models.py
models_content = open('schema_indexer/sql/plan_models.py', 'r').read()

models_content = models_content.replace(
    'from typing import Any, Literal',
    'from typing import Any, Literal\n\ndef normalize_table(table: str) -> str:\n    return ".".join(table.split(".")[-2:])\n'
)

col_ref_new = """class ColumnRef(BaseModel):
    table: str = Field(min_length=1, description="Fully qualified table id: database.schema.table")
    column: str = Field(min_length=1)

    @model_validator(mode="before")
    @classmethod
    def normalize_table_name(cls, data: Any) -> Any:
        if isinstance(data, dict) and "table" in data:
            data["table"] = normalize_table(data["table"])
        return data

    @property
    def qualified_name(self) -> str:
        return f"{self.table}.{self.column}"
"""
models_content = re.sub(r'class ColumnRef\(BaseModel\):.*?def qualified_name.*?return f"\{self\.table\}\.\{self\.column\}"\n', col_ref_new, models_content, flags=re.DOTALL)

join_step_new = """class JoinStep(BaseModel):
    source_table: str = Field(min_length=1)
    source_columns: list[str] = Field(min_length=1)
    target_table: str = Field(min_length=1)
    target_columns: list[str] = Field(min_length=1)
    relationship: Literal["one_to_one", "one_to_many", "many_to_one", "many_to_many"] | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_tables(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "source_table" in data:
                data["source_table"] = normalize_table(data["source_table"])
            if "target_table" in data:
                data["target_table"] = normalize_table(data["target_table"])
        return data

    @model_validator(mode="after")
    def matching_key_arity(self) -> "JoinStep":
        if len(self.source_columns) != len(self.target_columns):
            raise ValueError("Join source_columns and target_columns must have the same length.")
        return self
"""
models_content = re.sub(r'class JoinStep\(BaseModel\):.*?return self\n', join_step_new, models_content, flags=re.DOTALL)

agg_new = """class Aggregation(BaseModel):
    output_name: str = Field(min_length=1)
    function: Literal["count", "sum", "avg", "min", "max"]
    column: ColumnRef | None = None
    distinct: bool = False
    grain: str | None = None
"""
models_content = re.sub(r'class Aggregation\(BaseModel\):.*?distinct: bool = False\n', agg_new, models_content, flags=re.DOTALL)

derived_new = """class CalculationNode(BaseModel):
    operator: Literal["+", "-", "*", "/", "ratio", "percentage", "custom"]
    left: str | "CalculationNode" | None = None
    right: str | "CalculationNode" | None = None
    operand: str | None = None

class DerivedCalculation(BaseModel):
    output_name: str = Field(min_length=1)
    kind: Literal["ratio", "difference", "percentage", "custom", "expression"] = "expression"
    numerator: str | None = None
    denominator: str | None = None
    expression: CalculationNode | None = None
    dependencies: list[str] = Field(default_factory=list)
    description: str = Field(min_length=1)
    semantic_unit: str | None = None
"""
models_content = re.sub(r'class DerivedCalculation\(BaseModel\):.*?description: str = Field\(min_length=1\)\n', derived_new, models_content, flags=re.DOTALL)

logical_plan_add = """class LogicalPlan(BaseModel):
    \"\"\"A model-readable reasoning artifact. It cannot contain SQL.\"\"\"

    @model_validator(mode="before")
    @classmethod
    def normalize_required_tables(cls, data: Any) -> Any:
        if isinstance(data, dict) and "required_tables" in data:
            data["required_tables"] = [normalize_table(t) for t in data["required_tables"]]
        return data

    dataset: str = Field(min_length=1)
"""
models_content = models_content.replace('class LogicalPlan(BaseModel):\n    """A model-readable reasoning artifact. It cannot contain SQL."""\n\n    dataset: str = Field(min_length=1)\n', logical_plan_add)

open('schema_indexer/sql/plan_models.py', 'w').write(models_content)
print("Updated plan_models.py")

# Update plan_validator.py
validator_content = open('schema_indexer/sql/plan_validator.py', 'r').read()

validator_content = validator_content.replace('def _display_table(table_id: str) -> str:\n        return ".".join(table_id.split(".")[-2:])\n', 'def _display_table(table_id: str) -> str:\n        from sql.plan_models import normalize_table\n        return normalize_table(table_id)\n')

validator_derived = """    @staticmethod
    def _validate_derived(plan: LogicalPlan, errors: list[str]) -> None:
        available = {aggregation.output_name for aggregation in plan.aggregations}
        for calculation in plan.derived_calculations:
            # Check old format
            if calculation.kind in {"ratio", "percentage"}:
                if not calculation.numerator or not calculation.denominator:
                    errors.append(f"Undefined ratio: {calculation.output_name} requires numerator and denominator.")
                    continue
                if calculation.numerator not in available or calculation.denominator not in available:
                    errors.append(f"Undefined ratio: {calculation.output_name} references unknown numerator or denominator.")
            
            # Check dependencies
            for dep in calculation.dependencies:
                if dep not in available and dep not in {c.output_name for c in plan.derived_calculations if c != calculation}:
                    errors.append(f"Undefined dependency: {calculation.output_name} references unknown {dep}.")

            available.add(calculation.output_name)"""
validator_content = re.sub(r'    @staticmethod\n    def _validate_derived.*?available\.add\(calculation\.output_name\)', validator_derived, validator_content, flags=re.DOTALL)

validator_grain = """    def _validate_joins(self, plan: LogicalPlan, context: SchemaContext, errors: list[str]) -> None:
        declared_edges = context.foreign_key_graph
        valid_steps: list[ContextEdge] = []
        for step in plan.join_path:
            if step.source_table not in plan.required_tables or step.target_table not in plan.required_tables:
                errors.append("Join path table omitted from required_tables: " + self._display_table(step.source_table if step.source_table not in plan.required_tables else step.target_table) + ".")
            matching = next((edge for edge in declared_edges if self._same_edge(step, edge)), None)
            if matching is None:
                errors.append(f"Join is outside the FK graph: {self._display_table(step.source_table)} -> {self._display_table(step.target_table)}.")
            else:
                valid_steps.append(matching)
            
            if step.relationship:
                if step.relationship == "one_to_many":
                    errors.append(f"Fanout warning: {step.source_table} to {step.target_table} is one-to-many.")"""
validator_content = validator_content.replace('    def _validate_joins(self, plan: LogicalPlan, context: SchemaContext, errors: list[str]) -> None:\n        declared_edges = context.foreign_key_graph\n        valid_steps: list[ContextEdge] = []\n        for step in plan.join_path:\n            if step.source_table not in plan.required_tables or step.target_table not in plan.required_tables:\n                errors.append("Join path table omitted from required_tables: " + self._display_table(step.source_table if step.source_table not in plan.required_tables else step.target_table) + ".")\n            matching = next((edge for edge in declared_edges if self._same_edge(step, edge)), None)\n            if matching is None:\n                errors.append(f"Join is outside the FK graph: {self._display_table(step.source_table)} -> {self._display_table(step.target_table)}.")\n            else:\n                valid_steps.append(matching)\n', validator_grain)

open('schema_indexer/sql/plan_validator.py', 'w').write(validator_content)
print("Updated plan_validator.py")

# Update context.py
context_content = open('schema_indexer/sql/context.py', 'r').read()

context_update = """from sql.plan_models import normalize_table

class ContextTable(BaseModel):
    table_id: str
    description: str | None = None
    columns: list[ContextColumn]
    primary_keys: list[str] = Field(default_factory=list)
    foreign_keys: list[dict] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def normalize_table_name(cls, data: Any) -> Any:
        if isinstance(data, dict) and "table_id" in data:
            data["table_id"] = normalize_table(data["table_id"])
        return data

    def column_map(self) -> dict[str, ContextColumn]:
        return {column.name: column for column in self.columns}


class ContextEdge(BaseModel):
    source_table: str
    target_table: str
    source_columns: list[str]
    target_columns: list[str]

    @model_validator(mode="before")
    @classmethod
    def normalize_tables(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "source_table" in data:
                data["source_table"] = normalize_table(data["source_table"])
            if "target_table" in data:
                data["target_table"] = normalize_table(data["target_table"])
        return data

    @classmethod
    def from_fk(cls, edge: ForeignKeyEdge) -> "ContextEdge":
        return cls(
            source_table=normalize_table(edge.source),
            target_table=normalize_table(edge.target),
            source_columns=list(edge.source_columns),
            target_columns=list(edge.target_columns),
        )


class SchemaContext(BaseModel):
    question: str
    dataset: str
    candidate_table_ids: list[str]
    tables: list[ContextTable]
    foreign_key_graph: list[ContextEdge]

    @model_validator(mode="before")
    @classmethod
    def normalize_candidates(cls, data: Any) -> Any:
        if isinstance(data, dict) and "candidate_table_ids" in data:
            data["candidate_table_ids"] = [normalize_table(t) for t in data["candidate_table_ids"]]
        return data
"""
context_content = re.sub(r'class ContextTable\(BaseModel\):.*?foreign_key_graph: list\[ContextEdge\]\n', context_update, context_content, flags=re.DOTALL)
context_content = context_content.replace('from pydantic import BaseModel, Field\n', 'from typing import Any\nfrom pydantic import BaseModel, Field, model_validator\n')

open('schema_indexer/sql/context.py', 'w').write(context_content)
print("Updated context.py")

