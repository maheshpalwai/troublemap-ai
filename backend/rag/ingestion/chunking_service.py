
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.core.config import get_settings
from backend.rag.ingestion.preprocessing_service import preprocess_documents


def split_documents(
    documents: list[Document],
) -> list[Document]:
    """
    Preprocess and split documents into smaller chunks.

    Each chunk preserves the original document metadata and receives
    its own chunk_index.
    """
    if not documents:
        return []

    settings = get_settings()

    # Step 1: Clean and normalize document content.
    processed_documents = preprocess_documents(documents)

    if not processed_documents:
        return []

    # Step 2: Configure the recursive text splitter.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    # Step 3: Split each document independently.
    all_chunks = []

    for document in processed_documents:
        chunks = splitter.split_documents([document])

        # Step 4: Assign a chunk index within each source document.
        for index, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = index

        all_chunks.extend(chunks)

    return all_chunks
