
import re

from langchain_core.documents import Document


DOCUMENT_ID_PATTERN = re.compile(
    r"^\s*document\s+id\s*:\s*([A-Z][A-Z0-9-]+)",
    re.IGNORECASE | re.MULTILINE,
)


def extract_document_code(
    documents: list[Document],
) -> str | None:
    for document in documents:
        text = document.page_content.replace("**", "")

        match = DOCUMENT_ID_PATTERN.search(text)

        if match:
            return match.group(1)

    return None
