import re

file_path = "C:/Users/Rahul/Desktop/Kea Data/src/sql/plan_models.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update ColumnRef
rep_1 = """class ColumnRef(BaseModel):
    table: str = Field(min_length=1, description="Fully qualified table id: database.schema.table")
    column: str = Field(min_length=1)
    concept: str | None = None
    source_phrase: str | None = None"""

content = re.sub(
    r"class ColumnRef\(BaseModel\):\n    table: str.*?    column: str = Field\(min_length=1\)",
    rep_1,
    content,
    flags=re.DOTALL
)

# 2. Add ColumnComparison and PopulationDefinition before FilterCondition
rep_2 = """class ColumnComparison(BaseModel):
    left: ColumnRef
    operator: Literal["=", "!=", "<", "<=", ">", ">="]
    right: ColumnRef

class PopulationDefinition(BaseModel):
    entity_concept: str
    conditions: list[Any] = Field(default_factory=list)

class FilterCondition(BaseModel):"""

content = re.sub(
    r"class FilterCondition\(BaseModel\):",
    rep_2,
    content
)

# 3. Update DerivedCalculation
rep_3 = """class DerivedCalculation(BaseModel):
    output_name: str = Field(min_length=1)
    kind: Literal["ratio", "difference", "percentage", "custom", "expression"] = "expression"
    numerator: str | None = None
    denominator: str | None = None
    expression: CalculationNode | None = None
    dependencies: list[str] = Field(default_factory=list)
    description: str = Field(min_length=1)
    semantic_unit: str | None = None
    metric_identity: str | None = None
    eligible_population: PopulationDefinition | None = None
    numerator_population: PopulationDefinition | None = None
    denominator_population: PopulationDefinition | None = None"""

content = re.sub(
    r"class DerivedCalculation\(BaseModel\):.*?semantic_unit: str \| None = None",
    rep_3,
    content,
    flags=re.DOTALL
)

# 4. Update LogicalPlan to include column_comparisons
rep_4 = """class LogicalPlan(BaseModel):
    \"\"\"A model-readable reasoning artifact. It cannot contain SQL.\"\"\"

    @model_validator(mode="before")
    @classmethod
    def normalize_required_tables(cls, data: Any) -> Any:
        if isinstance(data, dict) and "required_tables" in data:
            data["required_tables"] = [normalize_table(t) for t in data["required_tables"]]
        return data

    dataset: str = Field(min_length=1)
    required_tables: list[str] = Field(min_length=1)
    join_path: list[JoinStep] = Field(default_factory=list)
    selected_fields: list[SelectedField] = Field(default_factory=list)
    filters: list[FilterCondition] = Field(default_factory=list)
    column_comparisons: list[ColumnComparison] = Field(default_factory=list)"""

content = re.sub(
    r"class LogicalPlan\(BaseModel\):.*?filters: list\[FilterCondition\] = Field\(default_factory=list\)",
    rep_4,
    content,
    flags=re.DOTALL
)

# 5. Add to referenced_columns
rep_5 = """    def referenced_columns(self) -> list[ColumnRef]:
        columns = [field.column for field in self.selected_fields if field.column]
        columns.extend(filter_.column for filter_ in self.filters)
        for comp in self.column_comparisons:
            columns.extend([comp.left, comp.right])
        columns.extend(condition.column for condition in self.date_conditions)"""

content = re.sub(
    r"    def referenced_columns\(self\) -> list\[ColumnRef\]:\n        columns = \[field.column for field in self.selected_fields if field.column\]\n        columns.extend\(filter_.column for filter_ in self.filters\)\n        columns.extend\(condition.column for condition in self.date_conditions\)",
    rep_5,
    content,
    flags=re.DOTALL
)


with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Patched plan_models.py successfully.")
