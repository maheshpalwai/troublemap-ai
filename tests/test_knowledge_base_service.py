
from unittest.mock import patch

import pytest

from backend.rag.ingestion.knowledge_base_service import ingest_directory


def test_ingest_directory():
    with patch(
        "backend.rag.ingestion.knowledge_base_service.ingest_document"
    ) as mock_ingest:
        mock_ingest.side_effect = [
            {
                "source": "guide1.md",
                "total_chunks": 5,
                "status": "indexed",
            },
            {
                "source": "guide2.md",
                "total_chunks": 3,
                "status": "indexed",
            },
        ]

        with patch(
            "backend.rag.ingestion.knowledge_base_service.Path.rglob"
        ) as mock_rglob:
            from pathlib import Path

            mock_rglob.return_value = [
                Path("guide1.md"),
                Path("guide2.md"),
            ]

            with patch.object(Path, "is_file", return_value=True):
                with patch.object(Path, "is_dir", return_value=True):
                    with patch.object(Path, "exists", return_value=True):
                        result = ingest_directory("sample_documents")

    assert result["total_files"] == 2
    assert result["indexed_files"] == 2
    assert result["failed_files"] == 0
    assert result["total_chunks"] == 8


def test_invalid_directory():
    with pytest.raises(NotADirectoryError):
        ingest_directory("directory_that_does_not_exist")
