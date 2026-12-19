
from unittest.mock import MagicMock, patch

from backend.rag.ingestion.embedding_service import (
    generate_embeddings,
    get_embedding_dimension,
)


@patch("backend.rag.ingestion.embedding_service.get_embedding_model")
def test_generate_embeddings(mock_get_model):
    mock_model = MagicMock()
    mock_model.encode.return_value = MagicMock(
        tolist=lambda: [[0.1, 0.2, 0.3]]
    )
    mock_get_model.return_value = mock_model

    embeddings = generate_embeddings(["API returns 503"])

    assert len(embeddings) == 1
    assert len(embeddings[0]) == 3


@patch("backend.rag.ingestion.embedding_service.get_embedding_model")
def test_get_embedding_dimension(mock_get_model):
    mock_model = MagicMock()
    mock_model.get_sentence_embedding_dimension.return_value = 1024
    mock_get_model.return_value = mock_model

    assert get_embedding_dimension() == 1024


def test_empty_text_list():
    assert generate_embeddings([]) == []
