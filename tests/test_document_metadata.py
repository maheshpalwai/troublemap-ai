from langchain_core.documents import Document
from backend.rag.ingestion.document_metadata import extract_document_code


def test_extract_document_code():
    documents = [
        Document(page_content="Document ID: DB-001\nPostgreSQL operations guide.")
    ]
    assert extract_document_code(documents) == "DB-001"


def test_extract_document_code_from_markdown():
    documents = [
        Document(page_content="Document ID: NEX-ARCH-001\nArchitecture guide.")
    ]
    assert extract_document_code(documents) == "NEX-ARCH-001"


def test_extract_document_code_across_pages():
    documents = [
        Document(page_content="Architecture documentation."),
        Document(page_content="Document ID: API-001\nAPI guide."),
    ]
    assert extract_document_code(documents) == "API-001"


def test_missing_document_code():
    documents = [
        Document(page_content="General technical documentation.")
    ]
    assert extract_document_code(documents) is None
