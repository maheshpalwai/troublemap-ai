
from langchain_core.documents import Document

from backend.rag.ingestion.chunking_service import split_documents


def test_split_long_document():
    document = Document(
        page_content="Troubleshooting information. " * 200,
        metadata={"source": "guide.md"},
    )

    chunks = split_documents([document])

    assert len(chunks) > 1
    assert all(chunk.page_content for chunk in chunks)


def test_chunk_metadata_is_preserved():
    document = Document(
        page_content="API troubleshooting information. " * 100,
        metadata={
            "source": "api_guide.md",
            "page_number": 2,
        },
    )

    chunks = split_documents([document])

    assert chunks[0].metadata["source"] == "api_guide.md"
    assert chunks[0].metadata["page_number"] == 2


def test_chunk_index_is_added():
    document = Document(
        page_content="Deployment troubleshooting. " * 200,
    )

    chunks = split_documents([document])

    assert chunks[0].metadata["chunk_index"] == 0

    for index, chunk in enumerate(chunks):
        assert chunk.metadata["chunk_index"] == index


def test_empty_document_list():
    assert split_documents([]) == []


def test_short_document_creates_one_chunk():
    document = Document(
        page_content="API returns HTTP 503.",
        metadata={"source": "api.md"},
    )

    chunks = split_documents([document])

    assert len(chunks) == 1
    assert chunks[0].page_content == "API returns HTTP 503."
