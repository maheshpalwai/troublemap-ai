
from backend.rag.retrieval.dense_retriever import dense_search


def test_live_dense_search():
    results = dense_search(
        "Why does the API return 503 errors after deployment?",
        top_k=5,
    )

    print("\nRetrieved documents:")

    for index, document in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", document.metadata.get("source"))
        print("Score:", document.metadata.get("retrieval_score"))
        print("Content:", document.page_content[:300])

    assert len(results) > 0
