from dataclasses import dataclass
from pathlib import Path
from core.config import Settings
from services.embedder import MistralEmbeddingFunction
from retrieval.retrieval import SchemaCatalog, SchemaRetriever
from sql.context import SchemaContextBuilder
from sql.planner import LogicalPlanner, MistralPlanProvider
from sql.sql_generator import MistralSQLGeneratorProvider, SQLGenerator, SQLPromptTemplate
from database.vector_store import get_collection
from semantic.extractor import LLMConceptExtractor
from semantic.registry import SemanticRegistry
from sql.plan_validator import LogicalPlanValidator

@dataclass
class CanonicalPipeline:
    settings: Settings
    retriever: SchemaRetriever
    context_builder: SchemaContextBuilder
    planner: LogicalPlanner
    generator: SQLGenerator

    @classmethod
    def build(cls, settings: Settings, schema_output: Path, sample_values = None) -> "CanonicalPipeline":
        if not settings.mistral_api_key:
            raise ValueError("mistral_api_key is required")
        api_key = settings.mistral_api_key.get_secret_value()
        embedder = MistralEmbeddingFunction(api_key, settings.mistral_minimum_interval_seconds)
        collection = get_collection(schema_output / "chroma_db", api_key, embedding_function=embedder)
        
        catalog = SchemaCatalog.load(schema_output)
        
        # Instantiate semantic components
        extractor = LLMConceptExtractor(api_key, settings.mistral_model)
        registry = SemanticRegistry()
        registry.populate_defaults()
        registry.validate_bindings(catalog)
        
        retriever = SchemaRetriever(
            collection=collection,
            catalog=catalog,
            candidate_count=8,
            query_embedding_function=embedder,
            mode="semantic",
            extractor=extractor,
            registry=registry
        )
        
        return cls(
            settings=settings,
            retriever=retriever,
            context_builder=SchemaContextBuilder(schema_output, sample_values=sample_values, registry=registry),
            planner=LogicalPlanner(MistralPlanProvider(api_key, settings.mistral_model, settings.mistral_minimum_interval_seconds), LogicalPlanValidator(registry)),
            generator=SQLGenerator(MistralSQLGeneratorProvider(api_key, settings.mistral_model), SQLPromptTemplate()),
        )
