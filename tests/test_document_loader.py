import fitz
import pytest
from docx import Document as DocxDocument

from backend.rag.ingestion.document_loader import load_document


def test_load_text_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("API troubleshooting guide", encoding="utf-8")

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert documents[0].page_content == "API troubleshooting guide"
    assert documents[0].metadata["file_type"] == "txt"


def test_load_markdown_file(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text("# API Guide\n\nHTTP 503 errors", encoding="utf-8")

    documents = load_document(str(file_path))

    assert "# API Guide" in documents[0].page_content
    assert documents[0].metadata["file_type"] == "md"


def test_load_docx_file(tmp_path):
    file_path = tmp_path / "sample.docx"

    doc = DocxDocument()
    doc.add_paragraph("Database troubleshooting")
    doc.save(file_path)

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert "Database troubleshooting" in documents[0].page_content


def test_load_pdf_file(tmp_path):
    file_path = tmp_path / "sample.pdf"

    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "API deployment troubleshooting")
    pdf.save(file_path)
    pdf.close()

    documents = load_document(str(file_path))

    assert len(documents) == 1
    assert "API deployment troubleshooting" in documents[0].page_content
    assert documents[0].metadata["page_number"] == 1


def test_unsupported_file(tmp_path):
    file_path = tmp_path / "sample.xlsx"
    file_path.write_text("Not supported")

    with pytest.raises(ValueError):
        load_document(str(file_path))


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        load_document("missing_document.pdf")


def test_empty_text_file(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        load_document(str(file_path))
