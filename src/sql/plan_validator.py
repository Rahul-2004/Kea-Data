"""Deterministic validation for logical plans before any SQL exists."""

from __future__ import annotations

from collections import deque

from sql.context import ContextEdge, SchemaContext
from sql.context import ContextEdge, SchemaContext
from sql.plan_models import ColumnRef, LogicalPlan, PlanValidationResult
from semantic.registry import SemanticRegistry


NUMERIC_TYPES = {"smallint", "integer", "bigint", "numeric", "decimal", "real", "double precision"}
DATE_TYPES = {"date", "timestamp without time zone", "timestamp with time zone"}


class LogicalPlanValidator:
    def __init__(self, registry: SemanticRegistry | None = None):
        self.registry = registry

    def validate(self, plan: LogicalPlan, context: SchemaContext) -> PlanValidationResult:
        errors: list[str] = []
        warnings: list[str] = []
        if plan.dataset != context.dataset:
            errors.append(f"Dataset mismatch: plan={plan.dataset}, routed={context.dataset}.")

        available_tables = context.table_map()
        for table_id in plan.required_tables:
            if table_id not in available_tables:
                errors.append(f"Invalid table: {self._display_table(table_id)}.")
        for reference in plan.referenced_columns():
            self._validate_column(reference, context, errors)
            if reference.table not in plan.required_tables:
                errors.append(f"Referenced table omitted from required_tables: {self._display_table(reference.table)}.")

        self._validate_joins(plan, context, errors, warnings)
        self._validate_aggregations(plan, context, errors)
        self._validate_grouping(plan, errors)
        self._validate_dates(plan, context, errors)
        self._validate_derived(plan, errors)
        self._validate_having_and_ordering(plan, errors)
        self._validate_concept_bindings(plan, context, errors)
        self._validate_payment_policies(plan, context, errors)
        self._warn_on_unknown_sample_values(plan, context, errors, warnings)
        return PlanValidationResult(
            valid=not errors, 
            errors=self._unique(errors), 
            semantic_fatal_errors=self._unique(errors),
            warnings=self._unique(warnings)
        )

    def _validate_column(self, reference: ColumnRef, context: SchemaContext, errors: list[str]) -> None:
        if context.column(reference.table, reference.column) is None:
            errors.append(f"Invalid column: {self._display_column(reference)}.")

    def _validate_joins(self, plan: LogicalPlan, context: SchemaContext, errors: list[str], warnings: list[str]) -> None:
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
                    has_unsafe_agg = False
                    for agg in plan.aggregations:
                        if agg.function in {"sum", "count"} and not agg.distinct:
                            decision = next((d for d in agg.fanout_decisions if d.edge_source_table == step.source_table and d.edge_target_table == step.target_table), None)
                            if not decision or decision.action == "reject":
                                has_unsafe_agg = True
                                break
                    if has_unsafe_agg:
                        errors.append(f"Unsafe fanout error: {step.source_table} to {step.target_table} is one-to-many, which alters SUM/COUNT metrics.")
                    else:
                        warnings.append(f"Fanout warning: {step.source_table} to {step.target_table} is one-to-many.")

        valid_tables = [table for table in plan.required_tables if table in context.table_map()]
        if len(valid_tables) < 2:
            return
        connected = self._reachable(valid_tables[0], valid_steps)
        for target in valid_tables[1:]:
            if target in connected:
                continue
            bridge = self._missing_bridge(valid_tables[0], target, declared_edges, set(plan.required_tables))
            if bridge:
                errors.append(f"Missing bridge table: {self._display_table(bridge)}.")
            else:
                errors.append(f"Join path does not connect {self._display_table(valid_tables[0])} to {self._display_table(target)}.")

    @staticmethod
    def _same_edge(step, edge: ContextEdge) -> bool:
        direct = (
            step.source_table == edge.source_table
            and step.target_table == edge.target_table
            and step.source_columns == edge.source_columns
            and step.target_columns == edge.target_columns
        )
        reverse = (
            step.source_table == edge.target_table
            and step.target_table == edge.source_table
            and step.source_columns == edge.target_columns
            and step.target_columns == edge.source_columns
        )
        return direct or reverse

    @staticmethod
    def _reachable(start: str, edges: list[ContextEdge]) -> set[str]:
        reached = {start}
        changed = True
        while changed:
            changed = False
            for edge in edges:
                if edge.source_table in reached and edge.target_table not in reached:
                    reached.add(edge.target_table)
                    changed = True
                if edge.target_table in reached and edge.source_table not in reached:
                    reached.add(edge.source_table)
                    changed = True
        return reached

    @staticmethod
    def _missing_bridge(start: str, target: str, edges: list[ContextEdge], planned: set[str]) -> str | None:
        adjacency: dict[str, set[str]] = {}
        for edge in edges:
            adjacency.setdefault(edge.source_table, set()).add(edge.target_table)
            adjacency.setdefault(edge.target_table, set()).add(edge.source_table)
        queue: deque[list[str]] = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            for neighbor in sorted(adjacency.get(path[-1], set())):
                if neighbor in visited:
                    continue
                next_path = [*path, neighbor]
                if neighbor == target:
                    return next((table for table in next_path[1:-1] if table not in planned), None)
                visited.add(neighbor)
                queue.append(next_path)
        return None

    def _validate_aggregations(self, plan: LogicalPlan, context: SchemaContext, errors: list[str]) -> None:
        for aggregation in plan.aggregations:
            if aggregation.function == "count" and aggregation.column is None:
                continue
            if aggregation.column is None:
                errors.append(f"Aggregation {aggregation.output_name} requires a source column.")
                continue
            column = context.column(aggregation.column.table, aggregation.column.column)
            if column is None:
                continue
            if aggregation.function in {"sum", "avg"} and column.data_type not in NUMERIC_TYPES:
                errors.append(f"Invalid aggregation: {aggregation.function.upper()} requires numeric column, got {self._display_column(aggregation.column)} ({column.data_type}).")

    @staticmethod
    def _validate_grouping(plan: LogicalPlan, errors: list[str]) -> None:
        if not plan.aggregations:
            return
        grouped = {(column.table, column.column) for column in plan.group_by}
        for field in plan.selected_fields:
            if field.kind == "column" and field.column and (field.column.table, field.column.column) not in grouped:
                errors.append(f"Aggregation grain mismatch: {field.column.qualified_name} is selected but not grouped.")

    def _validate_dates(self, plan: LogicalPlan, context: SchemaContext, errors: list[str]) -> None:
        for condition in plan.date_conditions:
            column = context.column(condition.column.table, condition.column.column)
            if column is None:
                continue
            if column.data_type not in DATE_TYPES:
                errors.append(f"Invalid date operation: {self._display_column(condition.column)} is {column.data_type}, not a date or timestamp.")
            if condition.operation == "between" and (not condition.start or not condition.end):
                errors.append(f"Invalid date operation: between requires start and end for {self._display_column(condition.column)}.")
            if condition.operation in {"relative_period", "bucket"} and condition.unit is None:
                errors.append(f"Invalid date operation: {condition.operation} requires a unit for {self._display_column(condition.column)}.")

    @staticmethod
    def _validate_derived(plan: LogicalPlan, errors: list[str]) -> None:
        available = {aggregation.output_name for aggregation in plan.aggregations}
        for calculation in plan.derived_calculations:
            if calculation.kind in {"ratio", "percentage"}:
                if not calculation.numerator or not calculation.denominator:
                    errors.append(f"Undefined ratio: {calculation.output_name} requires numerator and denominator.")
                    continue
                if calculation.numerator not in available or calculation.denominator not in available:
                    errors.append(f"Undefined ratio: {calculation.output_name} references unknown numerator or denominator.")
                
                # Check population mismatches
                if calculation.numerator_population and calculation.denominator_population:
                    if calculation.numerator_population.entity_concept != calculation.denominator_population.entity_concept:
                        errors.append(f"Population mismatch: {calculation.output_name} numerator entity {calculation.numerator_population.entity_concept} differs from denominator entity {calculation.denominator_population.entity_concept}.")
                    if calculation.eligible_population:
                        pass # Could add deeper checks here
            
            for dep in calculation.dependencies:
                if dep not in available and dep not in {c.output_name for c in plan.derived_calculations if c != calculation}:
                    errors.append(f"Undefined dependency: {calculation.output_name} references unknown {dep}.")

            available.add(calculation.output_name)

    @staticmethod
    def _validate_having_and_ordering(plan: LogicalPlan, errors: list[str]) -> None:
        outputs = plan.output_names()
        for condition in plan.having:
            if condition.metric not in outputs:
                errors.append(f"Invalid HAVING metric: {condition.metric} is not an aggregate or derived output.")
        for order in plan.order_by:
            if order.field not in outputs:
                errors.append(f"Invalid ordering field: {order.field} is not a selected, aggregate, or derived output.")

    def _validate_concept_bindings(self, plan: LogicalPlan, context: SchemaContext, errors: list[str]) -> None:
        def _validate_semantic_column_binding(concept: str | None, column_ref: ColumnRef | None, location: str):
            if not concept or not column_ref:
                return
            if self.registry:
                binding = self.registry.get_binding(concept)
                if binding:
                    # Verify table and column match the binding
                    table_name_parts = column_ref.table.split(".")
                    table = table_name_parts[-1]
                    dataset = table_name_parts[-2] if len(table_name_parts) >= 2 else context.dataset
                    if binding.dataset != dataset or binding.table != table or binding.column != column_ref.column:
                        errors.append(f"Invalid concept-to-column binding:\\n{concept} cannot use {dataset}.{table}.{column_ref.column}.")
                        return
            
            allowed_columns = context.semantic_concepts.get(concept)
            if allowed_columns and column_ref.qualified_name not in allowed_columns:
                errors.append(
                    f"Concept-to-column mismatch:\\n{concept} cannot use {column_ref.qualified_name}.\\nAllowed columns:\\n- " + "\\n- ".join(allowed_columns)
                )

        for filter_ in plan.filters:
            _validate_semantic_column_binding(filter_.concept, filter_.column, "filters")
        
        for condition in plan.date_conditions:
            _validate_semantic_column_binding(condition.column.concept if condition.column else None, condition.column, "date_conditions")
            
        for agg in plan.aggregations:
            _validate_semantic_column_binding(agg.column.concept if agg.column else None, agg.column, "aggregations")
            
        for field in plan.selected_fields:
            if field.kind == "column":
                _validate_semantic_column_binding(field.column.concept if field.column else None, field.column, "selected_fields")

    def _validate_payment_policies(self, plan: LogicalPlan, context: SchemaContext, errors: list[str]) -> None:
        for policy in getattr(plan, "payment_policies", []):
            if policy.table not in context.table_map():
                errors.append(f"Payment policy references unknown table {policy.table}.")
                continue
            if policy.table not in plan.required_tables:
                errors.append(f"Payment policy table omitted from required_tables: {policy.table}.")
            if not context.column(policy.table, policy.order_key):
                errors.append(f"Payment policy references unknown order_key {policy.order_key} in {policy.table}.")
            if not context.column(policy.table, policy.status_column):
                errors.append(f"Payment policy references unknown status_column {policy.status_column} in {policy.table}.")

    def _warn_on_unknown_sample_values(self, plan: LogicalPlan, context: SchemaContext, errors: list[str], warnings: list[str]) -> None:
        for filter_ in plan.filters:
            column = context.column(filter_.column.table, filter_.column.column)
            if not column or filter_.operator not in {"=", "in", "not_in"}:
                continue
            
            # If there's an explicit concept binding mismatch, it's already caught by _validate_concept_bindings
            
            if not column.sample_values:
                continue
                
            samples = {str(value).casefold() for value in column.sample_values}
            unknown = [str(value) for value in filter_.values if str(value).casefold() not in samples]
            
            if unknown:
                # Assuming domain_authority could be attached to context column in the future
                authority = getattr(column, "domain_authority", "sample")
                if authority in {"enum", "check_constraint", "lookup_table", "complete_profile"}:
                    errors.append(f"Fatal domain mismatch: Value not present in strictly constrained domain {authority} for {self._display_column(filter_.column)}: {', '.join(unknown)}.")
                else:
                    warnings.append(f"Value not present in supplied samples for {self._display_column(filter_.column)}: {', '.join(unknown)}.")

    @staticmethod
    def _display_table(table_id: str) -> str:
        from sql.plan_models import normalize_table
        return normalize_table(table_id)

    def _display_column(self, reference: ColumnRef) -> str:
        return f"{self._display_table(reference.table)}.{reference.column}"

    @staticmethod
    def _unique(values: list[str]) -> list[str]:
        return list(dict.fromkeys(values))
