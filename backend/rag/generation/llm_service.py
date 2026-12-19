
import re
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document

from backend.core.config import get_settings


CITATION_PATTERN = re.compile(r"\[Source\s+(\d+)\]", re.IGNORECASE)


@lru_cache
def get_llm() -> ChatGoogleGenerativeAI:
    settings = get_settings()

    if not settings.google_api_key:
        raise ValueError("Google API key is not configured.")

    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        google_api_key=settings.google_api_key,
        temperature=0.2,
    )


def build_prompt(
    query: str,
    documents: list[Document],
) -> str:
    context_parts = []

    for index, document in enumerate(documents, start=1):
        metadata = document.metadata

        source_details = [
            f"Source: {metadata.get('source', 'Unknown')}",
            f"Page: {metadata.get('page_number', 'Not available')}",
            f"Chunk: {metadata.get('chunk_index', 'Not available')}",
        ]

        context_parts.append(
            f"[Source {index}]\n"
            f"{' | '.join(source_details)}\n"
            f"{document.page_content}"
        )

    context = "\n\n".join(context_parts)

    allowed_sources = (
        ", ".join(
            f"[Source {index}]"
            for index in range(1, len(documents) + 1)
        )
    )

    return f"""
You are TroubleMap, an enterprise technical troubleshooting assistant.

Your job is to help employees diagnose and resolve technical problems
using the supplied company knowledge.

STRICT EVIDENCE RULES:

1. Use only the supplied context as evidence.
2. Never invent configurations, commands, root causes, or procedures.
3. Distinguish confirmed facts from possible causes.
4. If evidence is insufficient, clearly state what is unknown.
5. Do not recommend risky production changes without documented
   approval or escalation instructions.
6. Every factual claim requiring evidence must have an appropriate citation.
7. Never cite a source unless it supports the associated claim.
8. Do not assume that two incidents with similar symptoms share
   the same root cause.
9. If the context does not contain an answer, say so explicitly.

STRICT CITATION RULES:

1. The only valid citation labels are:
   {allowed_sources}

2. Never create, guess, or invent a source number.
3. Never cite a source number outside the allowed list.
4. If a fact cannot be supported by an available source,
   identify it as unknown instead of inventing a citation.
5. Use the exact citation format: [Source N].
6. Do not refer to sources that were not supplied.

Before completing your response, verify that every citation uses
one of the allowed source labels.

Provide your response using this structure:

## Problem Understanding
Summarize the reported problem.

## Possible Causes
List evidence-supported possible causes. Clearly distinguish
hypotheses from confirmed causes.

## Troubleshooting Steps
Provide ordered diagnostic steps. Explain what each step checks.

## Recommended Resolution
Provide a resolution only when supported by the supplied evidence.

## Evidence
Reference the relevant source labels.

## Limitations
Mention missing information or additional investigation required.

USER QUESTION:
{query}

RETRIEVED COMPANY KNOWLEDGE:
{context}
"""


def generate_answer(
    query: str,
    documents: list[Document],
) -> str:
    if not query or not query.strip():
        raise ValueError("Question cannot be empty.")

    if not documents:
        return (
            "I could not find relevant information in the "
            "company knowledge base to answer this question."
        )

    llm = get_llm()
    prompt = build_prompt(query, documents)

    response = llm.invoke(prompt)
    content = response.content

    if isinstance(content, str):
        answer = content

    elif isinstance(content, list):
        text_parts = [
            item["text"]
            for item in content
            if isinstance(item, dict)
            and item.get("type") == "text"
        ]
        answer = "\n".join(text_parts)

    else:
        answer = str(content)

    return answer
