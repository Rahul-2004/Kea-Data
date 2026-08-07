from __future__ import annotations

from semantic.models import GrainRef
from sql.context import SchemaContext
from sql.plan_models import LogicalPlan, FanoutDecision, FanoutAction, JoinCardinality, ReductionStrategy

class FanoutAnalyzer:
    def analyze(self, plan: LogicalPlan, context: SchemaContext) -> list[FanoutDecision]:
        decisions = []
        
        # Build fk map
        fk_map = {}
        for edge in context.foreign_key_graph:
            fk_map[(edge.source_table, edge.target_table)] = JoinCardinality.MANY_TO_ONE
            fk_map[(edge.target_table, edge.source_table)] = JoinCardinality.ONE_TO_MANY

        if not plan.required_tables:
            return decisions
            
        current_table = plan.required_tables[0]
        
        for step in plan.join_path:
            cardinality = fk_map.get((step.source_table, step.target_table), JoinCardinality.UNKNOWN)
            
            if cardinality == JoinCardinality.ONE_TO_MANY:
                for agg in plan.aggregations:
                    if agg.function in {"count", "sum"} and not agg.distinct:
                        action = FanoutAction.REDUCE
                        strategy = ReductionStrategy.PRE_AGGREGATE
                    else:
                        action = FanoutAction.PRESERVE
                        strategy = None
                        
                    decision = FanoutDecision(
                        metric_id=agg.output_name,
                        source_grain=GrainRef(entity_concept=current_table),
                        edge_source_table=step.source_table,
                        edge_target_table=step.target_table,
                        cardinality=cardinality,
                        action=action,
                        target_grain=GrainRef(entity_concept=step.target_table),
                        reduction_strategy=strategy.value if strategy else None,
                        reason=f"Fanout detected from {step.source_table} to {step.target_table}"
                    )
                    decisions.append(decision)
                    agg.fanout_decisions.append(decision)
            
            current_table = step.target_table

        return decisions
