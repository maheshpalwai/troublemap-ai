
from backend.rag.generation.llm_service import generate_answer
from backend.rag.retrieval.retrieval_service import retrieve_documents


def test_live_rag_generation():
    query = (
        "Our API returns 503 errors after deployment. "
        "How can we troubleshoot this?"
    )

    documents = retrieve_documents(query)

    answer = generate_answer(query, documents)

    print("\nTroubleMap Answer:\n")
    print(answer)

    assert answer.strip()
