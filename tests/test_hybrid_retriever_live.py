
from backend.rag.retrieval.hybrid_retriever import hybrid_search


def test_live_hybrid_search():
    results = hybrid_search(
        "Why does our API return 503 errors after deployment?",
        top_k=5,
    )

    print("\nHybrid Retrieval Results:")

    for index, document in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", document.metadata.get("source"))
        print("RRF Score:", document.metadata.get("rrf_score"))
        print("Content:", document.page_content[:300])

    assert len(results) > 0
