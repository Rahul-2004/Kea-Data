from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    database_url: str = 'postgresql://nl_sql_reader@localhost:5432/kea_data'
    allowed_schemas_csv: str = 'retail,university,logistics'
    # semantic_model_path: Path = Path('config/semantic_domains.yaml')

    mistral_api_key: SecretStr | None = None
    mistral_model: str = 'codestral-2508'
    mistral_base_url: str = 'https://api.mistral.ai'
    mistral_minimum_interval_seconds: float = Field(default=0.5, ge=0)
    mistral_max_tokens: int = Field(default=1800, ge=256, le=8192)

    dialect: str = 'postgres'
    initialize_on_startup: bool = True
    routing_min_score: float = Field(default=2.0, ge=0)
    routing_ambiguity_margin: float = Field(default=1.5, ge=0)
    retrieval_table_threshold: float = Field(default=2.0, ge=0)
    max_context_tables: int = Field(default=6, ge=1, le=12)
    max_context_metrics: int = Field(default=3, ge=1, le=8)
    max_verified_queries: int = Field(default=2, ge=0, le=5)
    difficult_candidate_count: int = Field(default=3, ge=1, le=3)
    sql_repair_attempts: int = Field(default=2, ge=0, le=2)

    statement_timeout_ms: int = Field(default=5_000, ge=100, le=60_000)
    max_result_rows: int = Field(default=200, ge=1, le=2_000)
    max_estimated_cost: float | None = Field(default=None, gt=0)
    deterministic_table_rows: int = Field(default=20, ge=1, le=100)

    @property
    def allowed_schemas(self) -> tuple[str, ...]:
        return tuple(part.strip() for part in self.allowed_schemas_csv.split(',') if part.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
