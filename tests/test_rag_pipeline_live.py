
from backend.rag.rag_pipeline import ask_troublemap



def test_live_troublemap_pipeline():
    query = (
        "Our API started returning 503 errors after "
        "deployment. How should we troubleshoot it?"
    )

    response = ask_troublemap(query)

    print("\nQUESTION:")
    print(response.question)

    print("\nANSWER:")
    print(response.answer)

    print("\nSOURCES:")

    for source in response.sources:
        print({
            "source": source.source,
            "page": source.page_number,
            "reranking_score": source.reranking_score,
            "excerpt": source.excerpt[:150],
        })

    print("\nPERFORMANCE:")
    print("Retrieved chunks:", response.retrieval_count)
    print("Retrieval time:", response.retrieval_time_ms, "ms")
    print("Generation time:", response.generation_time_ms, "ms")
    print("Total time:", response.total_time_ms, "ms")

    assert response.answer.strip()
    assert response.retrieval_count > 0
    assert len(response.sources) > 0
