
from unittest.mock import patch

from backend.models.retrieval_config import (
    RetrievalConfig,
    RetrievalStrategy,
)
from backend.rag.retrieval.retrieval_service import run_retrieval


def make_config(strategy):
    return RetrievalConfig(
        strategy=strategy,
        top_k=2,
        candidate_k=5,
    )


@patch("backend.rag.retrieval.retrieval_service.bm25_search")
@patch("backend.rag.retrieval.retrieval_service.dense_search")
def test_dense_strategy(mock_dense, mock_bm25):
    mock_dense.return_value = ["dense_1", "dense_2"]
    
    result = run_retrieval(
        "API troubleshooting",
        make_config(RetrievalStrategy.DENSE),
    )

    assert result["selected"] == ["dense_1", "dense_2"]
    mock_dense.assert_called_once_with("API troubleshooting", top_k=5)
    mock_bm25.assert_not_called()


@patch("backend.rag.retrieval.retrieval_service.bm25_search")
@patch("backend.rag.retrieval.retrieval_service.dense_search")
def test_bm25_strategy(mock_dense, mock_bm25):
    mock_bm25.return_value = ["bm25_1", "bm25_2"]

    result = run_retrieval(
        "API troubleshooting",
        make_config(RetrievalStrategy.BM25),
    )

    assert result["selected"] == ["bm25_1", "bm25_2"]
    mock_bm25.assert_called_once_with("API troubleshooting", top_k=5)
    mock_dense.assert_not_called()


@patch("backend.rag.retrieval.retrieval_service.reciprocal_rank_fusion")
@patch("backend.rag.retrieval.retrieval_service.bm25_search")
@patch("backend.rag.retrieval.retrieval_service.dense_search")
def test_hybrid_strategy(mock_dense, mock_bm25, mock_rrf):
    mock_dense.return_value = ["dense_1"]
    mock_bm25.return_value = ["bm25_1"]
    mock_rrf.return_value = ["hybrid_1", "hybrid_2"]

    result = run_retrieval(
        "API troubleshooting",
        make_config(RetrievalStrategy.HYBRID),
    )

    assert result["selected"] == ["hybrid_1", "hybrid_2"]
    mock_rrf.assert_called_once()


@patch("backend.rag.retrieval.retrieval_service.rerank_documents")
@patch("backend.rag.retrieval.retrieval_service.reciprocal_rank_fusion")
@patch("backend.rag.retrieval.retrieval_service.bm25_search")
@patch("backend.rag.retrieval.retrieval_service.dense_search")
def test_reranked_strategy(
    mock_dense,
    mock_bm25,
    mock_rrf,
    mock_reranker,
):
    mock_dense.return_value = ["dense_1"]
    mock_bm25.return_value = ["bm25_1"]
    mock_rrf.return_value = ["hybrid_1", "hybrid_2"]
    mock_reranker.return_value = ["reranked_1", "reranked_2"]

    result = run_retrieval(
        "API troubleshooting",
        make_config(RetrievalStrategy.RERANKED),
    )

    assert result["selected"] == ["reranked_1", "reranked_2"]
    mock_reranker.assert_called_once()
    mock_reranker.assert_called_once_with(
        "API troubleshooting",
        ["hybrid_1", "hybrid_2"],
        top_k=2,
    )


def test_empty_query_rejected():
    import pytest

    with pytest.raises(ValueError):
        run_retrieval("   ")


@patch("backend.rag.retrieval.retrieval_service.run_retrieval")
def test_retrieve_documents_uses_hybrid_strategy(mock_run):
    mock_run.return_value = {
        "selected": ["chunk_1", "chunk_2"]
    }

    from backend.rag.retrieval.retrieval_service import retrieve_documents

    result = retrieve_documents("API troubleshooting")

    assert result == ["chunk_1", "chunk_2"]

    config = mock_run.call_args.args[1]

    assert config.strategy == RetrievalStrategy.HYBRID