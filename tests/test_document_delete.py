from unittest.mock import MagicMock, patch

import pytest
from qdrant_client import models

from backend.rag.ingestion.document_service import (
    delete_indexed_document,
)


@patch("backend.rag.ingestion.document_service.get_qdrant_client")
@patch("backend.rag.ingestion.document_service.get_settings")
def test_delete_indexed_document(mock_settings, mock_client):
    mock_settings.return_value.qdrant_collection = "test_collection"

    client = MagicMock()
    mock_client.return_value = client

    client.collection_exists.return_value = True
    client.count.return_value = MagicMock(count=5)

    result = delete_indexed_document("document-123")

    assert result["document_id"] == "document-123"
    assert result["deleted_chunks"] == 5
    assert result["status"] == "deleted"

    client.delete.assert_called_once()


@patch("backend.rag.ingestion.document_service.get_qdrant_client")
@patch("backend.rag.ingestion.document_service.get_settings")
def test_delete_nonexistent_document(mock_settings, mock_client):
    mock_settings.return_value.qdrant_collection = "test_collection"

    client = MagicMock()
    mock_client.return_value = client

    client.collection_exists.return_value = True
    client.count.return_value = MagicMock(count=0)

    with pytest.raises(LookupError, match="Document not found"):
        delete_indexed_document("missing-document")

    client.delete.assert_not_called()


@patch("backend.rag.ingestion.document_service.get_qdrant_client")
@patch("backend.rag.ingestion.document_service.get_settings")
def test_delete_when_collection_missing(mock_settings, mock_client):
    mock_settings.return_value.qdrant_collection = "test_collection"

    client = MagicMock()
    mock_client.return_value = client

    client.collection_exists.return_value = False

    with pytest.raises(ValueError, match="collection does not exist"):
        delete_indexed_document("document-123")

    client.delete.assert_not_called()