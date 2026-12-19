from pathlib import Path

from backend.rag.ingestion.ingestion_service import ingest_document


documents_directory = Path("data/sample_documents")

files = sorted(documents_directory.rglob("*.md"))

print(f"Found {len(files)} sample documents.")

for file_path in files:
    result = ingest_document(str(file_path))

    print(
        f"Indexed: {result['source']} | "
        f"Chunks: {result['total_chunks']} | "
        f"ID: {result['document_id']}"
    )

print("Sample knowledge base re-indexing completed.")