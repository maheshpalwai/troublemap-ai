
from backend.rag.retrieval.bm25_retriever import bm25_search


def test_live_bm25_search():
    results = bm25_search(
        "HTTP 503 Kubernetes readiness probes deployment",
        top_k=5,
    )

    print("\nBM25 Results:")

    for index, document in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", document.metadata.get("source"))
        print("Score:", document.metadata.get("retrieval_score"))
        print("Content:", document.page_content[:300])

    assert len(results) > 0
