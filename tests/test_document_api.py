
from io import BytesIO
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.models.document_list_response import (
    DocumentListResponse,
    DocumentSummary,
)
from backend.models.document_delete_response import (
    DocumentDeleteResponse,
)


client = TestClient(app)


@patch("backend.api.routes.list_indexed_documents")
def test_list_documents(mock_list):
    mock_list.return_value = DocumentListResponse(
        total_documents=2,
        documents=[
            DocumentSummary(
                document_id="doc-1",
                filename="deployment_runbook.md",
                file_type="md",
                total_chunks=8,
            ),
            DocumentSummary(
                document_id="doc-2",
                filename="database_guide.pdf",
                file_type="pdf",
                total_chunks=5,
            ),
        ],
    )

    response = client.get("/api/v1/documents")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 2
    assert len(response.json()["documents"]) == 2
    assert response.json()["documents"][0]["total_chunks"] == 8


@patch("backend.api.routes.list_indexed_documents")
def test_list_documents_when_empty(mock_list):
    mock_list.return_value = DocumentListResponse(
        total_documents=0,
        documents=[],
    )

    response = client.get("/api/v1/documents")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 0
    assert response.json()["documents"] == []


@patch("backend.api.routes.ingest_document")
def test_upload_document_success(mock_ingest, tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.api.routes.DOCUMENTS_DIR",
        tmp_path,
    )

    mock_ingest.return_value = {
        "document_id": "test-document-id",
        "source": "runbook.txt",
        "total_chunks": 5,
        "total_embeddings": 5,
        "status": "indexed",
    }

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "runbook.txt",
                BytesIO(b"Sample troubleshooting document."),
                "text/plain",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "runbook.txt"
    assert response.json()["total_chunks"] == 5
    assert response.json()["status"] == "indexed"

    assert len(list(tmp_path.iterdir())) == 1


def test_upload_rejects_unsupported_file():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "malware.exe",
                BytesIO(b"sample"),
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400


@patch("backend.api.routes.ingest_document")
def test_upload_handles_indexing_failure(
    mock_ingest,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        "backend.api.routes.DOCUMENTS_DIR",
        tmp_path,
    )

    mock_ingest.side_effect = RuntimeError("Indexing failed")

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "runbook.txt",
                BytesIO(b"Sample document."),
                "text/plain",
            )
        },
    )

    assert response.status_code == 500
    assert "Document upload failed:" in response.json()["detail"]

    # Failed uploads must not leave files behind.
    assert list(tmp_path.iterdir()) == []


@patch("backend.api.routes.delete_indexed_document")
def test_delete_document(mock_delete):
    mock_delete.return_value = DocumentDeleteResponse(
        document_id="document-123",
        deleted_chunks=5,
        status="deleted",
    )

    response = client.delete(
        "/api/v1/documents/document-123"
    )

    assert response.status_code == 200
    assert response.json()["deleted_chunks"] == 5
    assert response.json()["status"] == "deleted"


@patch("backend.api.routes.delete_indexed_document")
def test_delete_nonexistent_document(mock_delete):
    mock_delete.side_effect = LookupError(
        "Document not found in the knowledge base."
    )

    response = client.delete(
        "/api/v1/documents/missing-document"
    )

    assert response.status_code == 404
