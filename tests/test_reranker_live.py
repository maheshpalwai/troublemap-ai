
from backend.rag.retrieval.reranker import rerank_documents
from backend.rag.retrieval.hybrid_retriever import hybrid_search


def test_live_reranking():
    query = "Why does our API return 503 errors after deployment?"

    candidates = hybrid_search(query, top_k=10)

    results = rerank_documents(
        query,
        candidates,
        top_k=5,
    )

    print("\nReranked Results:")

    for index, document in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", document.metadata.get("source"))
        print("Reranking score:", document.metadata.get("reranking_score"))
        print("Content:", document.page_content[:300])

    assert len(results) > 0
