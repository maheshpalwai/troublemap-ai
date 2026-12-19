
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TroubleMap"
    app_version: str = "0.1.0"
    environment: str = "development"

    google_api_key: str = ""

    llm_provider: str = "google"
    llm_model: str = "gemini-3.1-flash-lite"

    embedding_model: str = "BAAI/bge-m3"

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "troublemap_knowledge"

    chunk_size: int = 800
    chunk_overlap: int = 120

    retrieval_top_k: int = 10
    reranking_top_k: int = 5
    
    reranker_model: str = "BAAI/bge-reranker-v2-m3"


@lru_cache
def get_settings() -> Settings:
    return Settings()
