"""Tests for information retrieval evaluation metrics."""

from __future__ import annotations

from phantom.evaluation.metrics import (
    average_precision,
    dcg_at_k,
    mean_reciprocal_rank,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)


class TestNDCG:
    def test_perfect_ranking(self) -> None:
        retrieved = ["d1", "d2", "d3"]
        relevant = {"d1", "d2", "d3"}
        assert ndcg_at_k(retrieved, relevant, k=3) == 1.0

    def test_no_relevant_retrieved(self) -> None:
        retrieved = ["d4", "d5", "d6"]
        relevant = {"d1", "d2", "d3"}
        assert ndcg_at_k(retrieved, relevant, k=3) == 0.0

    def test_partial_relevant(self) -> None:
        retrieved = ["d1", "d4", "d2"]
        relevant = {"d1", "d2"}
        score = ndcg_at_k(retrieved, relevant, k=3)
        assert 0 < score <= 1.0

    def test_empty_relevant_set(self) -> None:
        retrieved = ["d1", "d2"]
        relevant: set[str] = set()
        assert ndcg_at_k(retrieved, relevant, k=2) == 0.0

    def test_empty_retrieved_list(self) -> None:
        relevant = {"d1", "d2"}
        assert ndcg_at_k([], relevant, k=10) == 0.0


class TestPrecision:
    def test_all_relevant(self) -> None:
        assert precision_at_k(["d1", "d2"], {"d1", "d2"}, k=2) == 1.0

    def test_none_relevant(self) -> None:
        assert precision_at_k(["d3", "d4"], {"d1", "d2"}, k=2) == 0.0

    def test_half_relevant(self) -> None:
        assert precision_at_k(["d1", "d3"], {"d1", "d2"}, k=2) == 0.5

    def test_k_zero(self) -> None:
        assert precision_at_k(["d1"], {"d1"}, k=0) == 0.0


class TestRecall:
    def test_full_recall(self) -> None:
        assert recall_at_k(["d1", "d2"], {"d1", "d2"}, k=2) == 1.0

    def test_partial_recall(self) -> None:
        assert recall_at_k(["d1", "d3"], {"d1", "d2"}, k=2) == 0.5

    def test_no_recall(self) -> None:
        assert recall_at_k(["d3", "d4"], {"d1", "d2"}, k=2) == 0.0

    def test_empty_relevant(self) -> None:
        assert recall_at_k(["d1"], set(), k=1) == 0.0


class TestMRR:
    def test_first_result_relevant(self) -> None:
        assert mean_reciprocal_rank(["d1", "d2"], {"d1"}) == 1.0

    def test_second_result_relevant(self) -> None:
        assert mean_reciprocal_rank(["d2", "d1"], {"d1"}) == 0.5

    def test_no_relevant(self) -> None:
        assert mean_reciprocal_rank(["d2", "d3"], {"d1"}) == 0.0


class TestAveragePrecision:
    def test_perfect_ranking(self) -> None:
        assert average_precision(["d1", "d2"], {"d1", "d2"}) == 1.0

    def test_no_relevant(self) -> None:
        assert average_precision(["d3", "d4"], {"d1", "d2"}) == 0.0

    def test_empty_relevant(self) -> None:
        assert average_precision(["d1", "d2"], set()) == 0.0

    def test_mixed_ranking(self) -> None:
        # d1 at rank 1, d2 at rank 3
        ap = average_precision(["d1", "d3", "d2"], {"d1", "d2"})
        expected = (1 / 1 + 2 / 3) / 2
        assert abs(ap - expected) < 1e-10
