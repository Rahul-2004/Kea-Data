from sql.context import SchemaContext, ContextTable, ContextColumn, ContextEdge
from semantic.models import GrainRef
from sql.plan_models import LogicalPlan, JoinStep, Aggregation, ColumnRef
from sql.fanout import FanoutAnalyzer
from sql.plan_validator import LogicalPlanValidator

def test_fanout_analyzer_one_to_many():
    context = SchemaContext(
        question="test",
        dataset="test_ds",
        candidate_table_ids=["test_ds.customers", "test_ds.orders"],
        tables=[
            ContextTable(
                table_id="test_ds.customers",
                columns=[ContextColumn(name="id", data_type="integer", nullable=False)]
            ),
            ContextTable(
                table_id="test_ds.orders",
                columns=[
                    ContextColumn(name="id", data_type="integer", nullable=False),
                    ContextColumn(name="customer_id", data_type="integer", nullable=False),
                    ContextColumn(name="amount", data_type="numeric", nullable=False),
                ]
            )
        ],
        foreign_key_graph=[
            ContextEdge(
                source_table="test_ds.orders",
                target_table="test_ds.customers",
                source_columns=["customer_id"],
                target_columns=["id"]
            )
        ]
    )

    plan = LogicalPlan(
        dataset="test_ds",
        required_tables=["test_ds.customers", "test_ds.orders"],
        join_path=[
            JoinStep(
                source_table="test_ds.customers",
                target_table="test_ds.orders",
                source_columns=["id"],
                target_columns=["customer_id"],
                relationship="one_to_many"
            )
        ],
        aggregations=[
            Aggregation(
                output_name="total_amount",
                function="sum",
                column=ColumnRef(table="test_ds.orders", column="amount")
            )
        ]
    )
    
    analyzer = FanoutAnalyzer()
    decisions = analyzer.analyze(plan, context)
    
    assert len(decisions) == 1
    decision = decisions[0]
    assert decision.action == "reduce"
    assert decision.reduction_strategy == "pre_aggregate"
    assert decision.cardinality == "1:N"

def test_plan_validator_with_fanout():
    context = SchemaContext(
        question="test",
        dataset="test_ds",
        candidate_table_ids=["test_ds.customers", "test_ds.orders"],
        tables=[
            ContextTable(
                table_id="test_ds.customers",
                columns=[ContextColumn(name="id", data_type="integer", nullable=False)]
            ),
            ContextTable(
                table_id="test_ds.orders",
                columns=[
                    ContextColumn(name="id", data_type="integer", nullable=False),
                    ContextColumn(name="customer_id", data_type="integer", nullable=False),
                    ContextColumn(name="amount", data_type="numeric", nullable=False),
                ]
            )
        ],
        foreign_key_graph=[
            ContextEdge(
                source_table="test_ds.orders",
                target_table="test_ds.customers",
                source_columns=["customer_id"],
                target_columns=["id"]
            )
        ]
    )
    
    plan = LogicalPlan(
        dataset="test_ds",
        required_tables=["test_ds.customers", "test_ds.orders"],
        join_path=[
            JoinStep(
                source_table="test_ds.customers",
                target_table="test_ds.orders",
                source_columns=["id"],
                target_columns=["customer_id"],
                relationship="one_to_many"
            )
        ],
        aggregations=[
            Aggregation(
                output_name="total_amount",
                function="sum",
                column=ColumnRef(table="test_ds.orders", column="amount")
            )
        ]
    )
    
    analyzer = FanoutAnalyzer()
    analyzer.analyze(plan, context)
    
    validator = LogicalPlanValidator()
    result = validator.validate(plan, context)
    assert result.valid
    assert not result.errors
    
def test_sql_validator_safe_fanout():
    from sql.sql_validator import SQLValidator
    context = SchemaContext(
        question="test",
        dataset="test_ds",
        candidate_table_ids=["test_ds.customers", "test_ds.orders"],
        tables=[
            ContextTable(
                table_id="test_ds.customers",
                columns=[ContextColumn(name="id", data_type="integer", nullable=False)]
            ),
            ContextTable(
                table_id="test_ds.orders",
                columns=[
                    ContextColumn(name="id", data_type="integer", nullable=False),
                    ContextColumn(name="customer_id", data_type="integer", nullable=False),
                    ContextColumn(name="amount", data_type="numeric", nullable=False),
                ]
            )
        ],
        foreign_key_graph=[
            ContextEdge(
                source_table="test_ds.orders",
                target_table="test_ds.customers",
                source_columns=["customer_id"],
                target_columns=["id"]
            )
        ]
    )
    
    plan = LogicalPlan(
        dataset="test_ds",
        required_tables=["test_ds.customers", "test_ds.orders"],
        join_path=[
            JoinStep(
                source_table="test_ds.customers",
                target_table="test_ds.orders",
                source_columns=["id"],
                target_columns=["customer_id"],
                relationship="one_to_many"
            )
        ],
        aggregations=[
            Aggregation(
                output_name="total_amount",
                function="sum",
                column=ColumnRef(table="test_ds.orders", column="amount")
            )
        ]
    )
    analyzer = FanoutAnalyzer()
    analyzer.analyze(plan, context)
    
    validator = SQLValidator(context)
    # Even though we don't do pre-aggregation in this SQL string, we are passing the plan which allows the fanout
    sql = "SELECT SUM(orders.amount) FROM test_ds.customers JOIN test_ds.orders ON customers.id = orders.customer_id"
    result = validator.validate(sql, plan)
    assert result.safe
    assert not any("Unsafe fanout" in e for e in result.errors)
