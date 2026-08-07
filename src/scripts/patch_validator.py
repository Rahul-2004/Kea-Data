import re

file_path = "C:/Users/Rahul/Desktop/Kea Data/src/sql/plan_validator.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update _warn_on_unknown_sample_values to also return fatal errors
rep_1 = """    def _warn_on_unknown_sample_values(self, plan: LogicalPlan, context: SchemaContext, errors: list[str], warnings: list[str]) -> None:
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
                    warnings.append(f"Value not present in supplied samples for {self._display_column(filter_.column)}: {', '.join(unknown)}.")"""

content = re.sub(
    r"    def _warn_on_unknown_sample_values\(self, plan: LogicalPlan, context: SchemaContext, warnings: list\[str\]\) -> None:.*?Warnings\.append\(f\"Value not present in supplied samples for \{self._display_column\(filter_.column\)\}: \{', '\.join\(unknown\)\}\.\"\)",
    rep_1,
    content,
    flags=re.DOTALL | re.IGNORECASE
)
# Note: I used a slightly less strict regex above because I'm replacing the whole function body. Let's make it strict.
content = re.sub(
    r"    def _warn_on_unknown_sample_values.*?def _display_table",
    rep_1 + "\n\n    @staticmethod\n    def _display_table",
    content,
    flags=re.DOTALL
)

# 2. Update validate() method call for _warn_on_unknown_sample_values
content = content.replace(
    "self._warn_on_unknown_sample_values(plan, context, warnings)",
    "self._warn_on_unknown_sample_values(plan, context, errors, warnings)"
)

# 3. Update _validate_derived to check populations
rep_2 = """    @staticmethod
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

            available.add(calculation.output_name)"""

content = re.sub(
    r"    @staticmethod\n    def _validate_derived.*?def _validate_having_and_ordering",
    rep_2 + "\n\n    @staticmethod\n    def _validate_having_and_ordering",
    content,
    flags=re.DOTALL
)

# 4. Elevate fanout warning to error if unsafe
rep_3 = """            if step.relationship:
                if step.relationship == "one_to_many":
                    # For now, unless we have explicit pre-aggregation or DISTINCT handling, flag as unsafe fanout
                    # Check if there are aggregations that could be multiplied
                    has_unsafe_agg = any(agg.function in {"sum", "count"} and not agg.distinct for agg in plan.aggregations)
                    if has_unsafe_agg:
                        errors.append(f"Unsafe fanout error: {step.source_table} to {step.target_table} is one-to-many, which alters SUM/COUNT metrics.")
                    else:
                        warnings.append(f"Fanout warning: {step.source_table} to {step.target_table} is one-to-many.")"""

content = re.sub(
    r"            if step\.relationship:\n                if step\.relationship == \"one_to_many\":\n                    errors\.append\(f\"Fanout warning: \{step\.source_table\} to \{step\.target_table\} is one-to-many\.\"\)",
    rep_3,
    content
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Patched plan_validator.py successfully.")
