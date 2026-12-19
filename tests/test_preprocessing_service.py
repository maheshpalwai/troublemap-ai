
from langchain_core.documents import Document

from backend.rag.ingestion.preprocessing_service import (
    clean_text,
    preprocess_documents,
)


def test_remove_extra_spaces():
    assert clean_text("API   returns    503") == "API returns 503"


def test_normalize_line_endings():
    result = clean_text("First line\r\nSecond line\rThird line")

    assert result == "First line\nSecond line\nThird line"


def test_remove_null_characters():
    assert clean_text("API\x00error") == "APIerror"


def test_preserve_technical_symbols():
    text = "HTTP 503 /api/v1/health DATABASE_URL != None"

    assert clean_text(text) == text


def test_remove_excessive_blank_lines():
    result = clean_text("First section\n\n\n\nSecond section")

    assert result == "First section\n\nSecond section"


def test_empty_text():
    assert clean_text("") == ""
    assert clean_text("   ") == ""


def test_preprocess_documents_preserves_metadata():
    documents = [
        Document(
            page_content="  API   troubleshooting  ",
            metadata={"source": "api_guide.md", "page_number": 2},
        )
    ]

    result = preprocess_documents(documents)

    assert len(result) == 1
    assert result[0].page_content == "API troubleshooting"
    assert result[0].metadata["source"] == "api_guide.md"
    assert result[0].metadata["page_number"] == 2


def test_preprocess_removes_empty_documents():
    documents = [
        Document(page_content="   "),
        Document(page_content="Valid document content"),
    ]

    result = preprocess_documents(documents)

    assert len(result) == 1
    assert result[0].page_content == "Valid document content"
