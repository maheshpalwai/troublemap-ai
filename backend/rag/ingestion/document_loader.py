
from pathlib import Path

import fitz
from docx import Document as DocxDocument
from langchain_core.documents import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def load_document(file_path: str) -> list[Document]:
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}")

    if extension == ".pdf":
        return _load_pdf(path)

    if extension == ".docx":
        return _load_docx(path)

    return _load_text(path)


def _load_pdf(path: Path) -> list[Document]:
    documents = []

    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text().strip()

            if not text:
                continue

            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": path.name,
                        "file_type": "pdf",
                        "page_number": page_number,
                    },
                )
            )

    if not documents:
        raise ValueError(f"No extractable text found in PDF: {path.name}")

    return documents


def _load_docx(path: Path) -> list[Document]:
    doc = DocxDocument(path)

    paragraphs = [
        paragraph.text.strip()
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    ]

    table_text = []

    for table in doc.tables:
        for row in table.rows:
            cells = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if cells:
                table_text.append(" | ".join(cells))

    text = "\n".join(paragraphs + table_text)

    if not text.strip():
        raise ValueError(f"No extractable text found in DOCX: {path.name}")

    return [
        Document(
            page_content=text,
            metadata={
                "source": path.name,
                "file_type": "docx",
            },
        )
    ]


def _load_text(path: Path) -> list[Document]:
    text = path.read_text(encoding="utf-8").strip()

    if not text:
        raise ValueError(f"Document is empty: {path.name}")

    return [
        Document(
            page_content=text,
            metadata={
                "source": path.name,
                "file_type": path.suffix.lower().lstrip("."),
            },
        )
    ]
