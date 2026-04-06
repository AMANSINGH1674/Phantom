"""Tests for federated query protocol and aggregation."""

from __future__ import annotations

import numpy as np

from phantom.config import PhantomConfig
from phantom.federation.aggregator import ResultAggregator, AggregatedResult
from phantom.federation.protocol import FederatedQueryProtocol
from phantom.silo.data_silo import NoisedSearchResult
from phantom.silo.manager import SiloManager


class TestResultAggregator:
    def _make_noised_result(
        self,
        doc_id: str,
        silo_id: str,
        embedding: np.ndarray,
        content_hash: str = "",
    ) -> NoisedSearchResult:
        return NoisedSearchResult(
            doc_id=doc_id,
            silo_id=silo_id,
            noised_embedding=embedding,
            score=0.0,
            content_hash=content_hash or f"hash-{doc_id}",
        )

    def test_aggregate_empty(self) -> None:
        agg = ResultAggregator()
        results = agg.aggregate(np.ones(8, dtype=np.float32), [], top_k=10)
        assert results == []

    def test_aggregate_ranks_by_cosine(self) -> None:
        agg = ResultAggregator()
        query = np.zeros(8, dtype=np.float32)
        query[0] = 1.0

        # Best match: aligned with query
        best_emb = query.copy()
        # Worst: orthogonal
        worst_emb = np.zeros(8, dtype=np.float32)
        worst_emb[1] = 1.0

        results = [
            self._make_noised_result("d-worst", "s1", worst_emb),
            self._make_noised_result("d-best", "s2", best_emb),
        ]
        aggregated = agg.aggregate(query, results, top_k=2)
        assert len(aggregated) == 2
        assert aggregated[0].doc_id == "d-best"
        assert aggregated[0].rank == 1
        assert aggregated[1].doc_id == "d-worst"

    def test_deduplication_by_hash(self) -> None:
        agg = ResultAggregator()
        query = np.ones(8, dtype=np.float32)
        emb = query / np.linalg.norm(query)

        # Two results with same content hash
        results = [
            self._make_noised_result("d1", "s1", emb, "same-hash"),
            self._make_noised_result("d1-copy", "s2", emb, "same-hash"),
        ]
        aggregated = agg.aggregate(query, results, top_k=10)
        assert len(aggregated) == 1

    def test_top_k_limits_output(self) -> None:
        agg = ResultAggregator()
        query = np.ones(8, dtype=np.float32)
        rng = np.random.default_rng(42)
        results = [
            self._make_noised_result(f"d{i}", "s1", rng.standard_normal(8).astype(np.float32))
            for i in range(20)
        ]
        aggregated = agg.aggregate(query, results, top_k=5)
        assert len(aggregated) == 5

    def test_zero_query_returns_empty(self) -> None:
        agg = ResultAggregator()
        query = np.zeros(8, dtype=np.float32)
        results = [self._make_noised_result("d1", "s1", np.ones(8, dtype=np.float32))]
        assert agg.aggregate(query, results) == []


class TestReciprocalRankFusion:
    def test_rrf_basic(self) -> None:
        agg = ResultAggregator()
        rng = np.random.default_rng(42)
        emb = rng.standard_normal(8).astype(np.float32)

        list1 = [
            NoisedSearchResult("d1", "s1", emb, 0.9, "h1"),
            NoisedSearchResult("d2", "s1", emb, 0.7, "h2"),
        ]
        list2 = [
            NoisedSearchResult("d2", "s2", emb, 0.8, "h2"),
            NoisedSearchResult("d1", "s1", emb, 0.6, "h1"),
        ]
        results = agg.reciprocal_rank_fusion([list1, list2], k=60, top_k=2)
        assert len(results) == 2
        # d2 appears rank 2 in list1 and rank 1 in list2 -> higher combined score
        # d1 appears rank 1 in list1 and rank 2 in list2 -> same combined score
        # Both should appear


class TestFederatedProtocol:
    def _build_system(self) -> tuple[PhantomConfig, SiloManager]:
        config = PhantomConfig()
        config.embedding.use_mock = True
        manager = SiloManager(config)
        manager.initialize()
        manager.load_sample_data()
        return config, manager

    def test_query_returns_results(self) -> None:
        config, manager = self._build_system()
        protocol = FederatedQueryProtocol(manager, config)
        result = protocol.query("gene therapy advances", epsilon=1.0, top_k=5)
        assert result.silos_queried == 5
        assert result.silos_responded > 0
        assert len(result.results) <= 5
        assert result.epsilon_per_silo == 1.0

    def test_query_with_content(self) -> None:
        config, manager = self._build_system()
        protocol = FederatedQueryProtocol(manager, config)
        result = protocol.query_with_content("gene therapy", epsilon=1.0, top_k=3)
        # At least some results should have content populated
        contents = [r.content for r in result.results if r.content]
        assert len(contents) > 0

    def test_query_specific_silos(self) -> None:
        config, manager = self._build_system()
        protocol = FederatedQueryProtocol(manager, config)
        result = protocol.query("test", epsilon=1.0, silo_ids=["medical"])
        # Only one silo queried
        assert result.silos_queried == 1

    def test_budget_exhaustion(self) -> None:
        config = PhantomConfig()
        config.embedding.use_mock = True
        # Set very small budgets
        for silo in config.silos:
            silo.epsilon_budget = 2.0
        manager = SiloManager(config)
        manager.initialize()
        manager.load_sample_data()
        protocol = FederatedQueryProtocol(manager, config)

        # First query: epsilon=2.0 -> uses full budget
        r1 = protocol.query("test", epsilon=2.0, top_k=5)
        assert r1.silos_responded > 0

        # Second query: all budgets exhausted
        r2 = protocol.query("test", epsilon=2.0, top_k=5)
        assert r2.silos_responded == 0
        assert r2.silos_exhausted == 5
