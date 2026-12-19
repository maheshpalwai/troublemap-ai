
import re
import unicodedata

from langchain_core.documents import Document


def clean_text(text: str) -> str:
    if not text or not text.strip():
        return ""

    # Normalize Unicode characters.
    text = unicodedata.normalize("NFKC", text)

    # Remove null characters.
    text = text.replace("\x00", "")

    # Normalize line endings.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unwanted control characters while preserving newlines and tabs.
    text = "".join(
        char for char in text
        if char in "\n\t" or unicodedata.category(char) != "Cc"
    )

    # Replace tabs with spaces.
    text = text.replace("\t", " ")

    # Remove repeated spaces.
    text = re.sub(r" {2,}", " ", text)

    # Remove excessive blank lines.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def preprocess_documents(
    documents: list[Document],
) -> list[Document]:
    processed_documents = []

    for document in documents:
        cleaned_text = clean_text(document.page_content)

        if not cleaned_text:
            continue

        processed_documents.append(
            Document(
                page_content=cleaned_text,
                metadata=document.metadata.copy(),
            )
        )

    return processed_documents
