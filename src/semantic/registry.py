from typing import Optional
from semantic.models import SemanticBinding, MetricDefinition, EntityDefinition, ExtractedConcept

class SemanticRegistry:
    def __init__(self):
        self.bindings: dict[str, SemanticBinding] = {}
        self.metrics: dict[str, MetricDefinition] = {}
        self.entities: dict[str, EntityDefinition] = {}

    def register_binding(self, binding: SemanticBinding):
        existing = self.bindings.get(binding.concept)
        if existing:
            # allow idempotent registration
            if existing.dataset != binding.dataset or existing.table != binding.table or existing.column != binding.column:
                raise ValueError(f"Conflicting registration for concept {binding.concept}")
        self.bindings[binding.concept] = binding

    def register_metric(self, metric: MetricDefinition):
        self.metrics[metric.name] = metric
        for alias in metric.aliases:
            self.metrics[alias] = metric

    def register_entity(self, entity: EntityDefinition):
        self.entities[entity.concept] = entity

    def get_binding(self, concept: str) -> Optional[SemanticBinding]:
        return self.bindings.get(concept)

    def get_metric(self, concept: str) -> Optional[MetricDefinition]:
        return self.metrics.get(concept)

    def get_entity(self, concept: str) -> Optional[EntityDefinition]:
        return self.entities.get(concept)

    def normalize_concept(self, extracted: ExtractedConcept) -> str | None:
        # Simplistic normalization mapping: replace spaces with underscores
        normalized = extracted.source_phrase.lower().replace(" ", "_")
        
        if normalized in self.bindings:
            return normalized
        if normalized in self.metrics:
            return normalized
        if normalized in self.entities:
            return normalized
        return None

    def populate_defaults(self):
        # Known verified physical bindings
        bindings = [
            # SemanticBinding(concept="order_status", dataset="retail", table="sales_orders", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="payment_status", dataset="retail", table="payments", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="return_status", dataset="retail", table="returns", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="retail_shipment_status", dataset="retail", table="shipments", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="customer_status", dataset="retail", table="customers", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="logistics_invoice_status", dataset="logistics", table="invoices", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="logistics_shipment_status", dataset="logistics", table="shipments", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="submission_status", dataset="university", table="assignment_submissions", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="enrollment_status", dataset="university", table="enrollments", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="scholarship_status", dataset="university", table="scholarships", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="section_status", dataset="university", table="sections", column="status", binding_type="status", authoritative=True),
            # SemanticBinding(concept="brand", dataset="retail", table="products", column="brand", binding_type="dimension", authoritative=True),
            # SemanticBinding(concept="sales_revenue", dataset="retail", table="sales_orders", column="total_amount", binding_type="measure", authoritative=True),
            # SemanticBinding(concept="product_cost", dataset="retail", table="products", column="unit_cost", binding_type="measure", authoritative=True),
            # SemanticBinding(concept="actual_delivery_timestamp", dataset="logistics", table="shipments", column="delivered_at", binding_type="temporal", authoritative=True),
            # SemanticBinding(concept="delivery_commitment_timestamp", dataset="logistics", table="shipments", column="promised_delivery_at", binding_type="temporal", authoritative=True),
            # SemanticBinding(concept="estimated_delivery_timestamp", dataset="retail", table="shipments", column="estimated_delivery_date", binding_type="temporal", authoritative=True),
            # SemanticBinding(concept="retail_actual_delivery_timestamp", dataset="retail", table="shipments", column="delivered_at", binding_type="temporal", authoritative=True)
        ]
        for b in bindings:
            self.register_binding(b)

        from semantic.models import MetricDefinition, MetricDependency
        
        metrics = [
            # MetricDefinition(name="gross_margin", aliases=["gross margin", "gross margin percentage"], base_entity="sales_orders", required_concepts=["brand", "sales_revenue", "product_cost"]),
            # MetricDefinition(name="discount_percentage", aliases=["discount percentage"], base_entity="sales_orders", required_concepts=["brand", "discount_amount", "base_price"]),
            # MetricDefinition(name="return_rate", aliases=["return rate"], base_entity="returns", required_concepts=["returned_items", "all_items"])
        ]
        for m in metrics:
            self.register_metric(m)

    def validate_bindings(self, catalog):
        for concept, binding in self.bindings.items():
            table_id = f"{binding.dataset}.{binding.table}"
            # find table in catalog
            # catalog tables use database.dataset.table
            found_table = False
            for t_id, table_schema in catalog.tables.items():
                if table_schema.dataset == binding.dataset and table_schema.table == binding.table:
                    found_table = True
                    if binding.column and binding.column not in table_schema.columns:
                        raise ValueError(f"Invalid registry binding for {concept}: column {binding.column} not found in {table_id}")
                    break
            if not found_table:
                raise ValueError(f"Invalid registry binding for {concept}: table {table_id} does not exist in catalog")
