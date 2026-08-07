from typing import Optional
from semantic.models import SemanticBinding, MetricDefinition, EntityDefinition, ExtractedConcept

class SemanticRegistry:
    def __init__(self):
        self.bindings: dict[str, SemanticBinding] = {}
        self.metrics: dict[str, MetricDefinition] = {}
        self.entities: dict[str, EntityDefinition] = {}

    def register_binding(self, binding: SemanticBinding):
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

    def normalize_concept(self, extracted: ExtractedConcept) -> str:
        # Simplistic normalization mapping: replace spaces with underscores
        normalized = extracted.concept.lower().replace(" ", "_")
        
        if normalized in self.bindings:
            return normalized
        if normalized in self.metrics:
            return normalized
        if normalized in self.entities:
            return normalized
            
        return normalized
