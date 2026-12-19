
from backend.core.config import get_settings


def test_settings_load_defaults():
    settings = get_settings()

    assert settings.app_name == "TroubleMap"
    assert settings.llm_provider == "google"
    assert settings.embedding_model == "BAAI/bge-m3"
    assert settings.chunk_size == 800
    assert settings.chunk_overlap == 120
    assert settings.retrieval_top_k == 10
