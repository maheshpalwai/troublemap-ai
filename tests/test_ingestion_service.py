
from unittest.mock import MagicMock, patch

from langchain_core.documents import Document

from backend.rag.ingestion.ingestion_service import ingest_document


@patch("backend.rag.ingestion.ingestion_service.get_qdrant_client")
@patch("backend.rag.ingestion.ingestion_service.get_embedding_dimension")
@patch("backend.rag.ingestion.ingestion_service.create_collection")
@patch("backend.rag.ingestion.ingestion_service.generate_embeddings")
@patch("backend.rag.ingestion.ingestion_service.split_documents")
@patch("backend.rag.ingestion.ingestion_service.load_document")
def test_ingest_document(
    mock_load,
    mock_split,
    mock_embeddings,
    mock_create_collection,
    mock_dimension,
    mock_client,
):
    document = Document(
        page_content="API returns 503 after deployment.",
        metadata={"source": "api_guide.md"},
    )

    mock_load.return_value = [document]
    mock_split.return_value = [document]
    mock_embeddings.return_value = [[0.1, 0.2, 0.3]]
    mock_dimension.return_value = 3

    client = MagicMock()
    mock_client.return_value = client

    result = ingest_document("data/sample_documents/api/api_error_troubleshooting_guide.md")

    assert result["status"] == "indexed"
    assert result["total_chunks"] == 1
    assert result["total_embeddings"] == 1

    mock_create_collection.assert_called_once()
    client.delete.assert_called_once()
    client.upsert.assert_called_once()
