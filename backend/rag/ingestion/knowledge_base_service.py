
from pathlib import Path

from backend.rag.ingestion.document_loader import SUPPORTED_EXTENSIONS
from backend.rag.ingestion.ingestion_service import ingest_document


def ingest_directory(directory_path: str) -> dict:
    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        raise NotADirectoryError(
            f"Knowledge base directory not found: {directory_path}"
        )

    files = sorted(
        path
        for path in directory.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    results = []
    failures = []

    for file_path in files:
        try:
            result = ingest_document(str(file_path))
            results.append(result)
        except Exception as error:
            failures.append({
                "source": file_path.name,
                "error": str(error),
            })

    return {
        "total_files": len(files),
        "indexed_files": len(results),
        "failed_files": len(failures),
        "total_chunks": sum(
            result["total_chunks"] for result in results
        ),
        "results": results,
        "failures": failures,
    }
