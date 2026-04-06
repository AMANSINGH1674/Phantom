"""Tests for in-memory vector store."""

from __future__ import annotations

import numpy as np
import pytest

from phantom.vectorstore.memory import InMemoryVectorStore, Document


class TestInMemoryVectorStore:
    def _make_store(self, dim: int = 8) -> InMemoryVectorStore:
        return InMemoryVectorStore(dimension=dim)

    def _random_unit(self, dim: int = 8, seed: int = 0) -> np.ndarray:
        rng = np.random.default_rng(seed)
        v = rng.standard_normal(dim).astype(np.float32)
        return v / np.linalg.norm(v)

    def test_add_and_get(self) -> None:
        store = self._make_store()
        emb = self._random_unit()
        store.add("d1", "hello world", emb)
        doc = store.get("d1")
        assert doc is not None
        assert doc.content == "hello world"
        assert doc.doc_id == "d1"

    def test_size(self) -> None:
        store = self._make_store()
        assert store.size == 0
        store.add("d1", "a", self._random_unit(seed=1))
        store.add("d2", "b", self._random_unit(seed=2))
        assert store.size == 2

    def test_get_missing_returns_none(self) -> None:
        store = self._make_store()
        assert store.get("missing") is None

    def test_remove(self) -> None:
        store = self._make_store()
        store.add("d1", "a", self._random_unit())
        assert store.remove("d1")
        assert store.get("d1") is None
        assert store.size == 0

    def test_remove_nonexistent(self) -> None:
        store = self._make_store()
        assert not store.remove("missing")

    def test_wrong_dimension_raises(self) -> None:
        store = self._make_store(dim=8)
        with pytest.raises(ValueError, match="Expected dimension"):
            store.add("d1", "a", np.ones(16, dtype=np.float32))

    def test_search_returns_sorted_by_similarity(self) -> None:
        store = self._make_store()
        # Create a query vector and docs with known similarity
        query = np.zeros(8, dtype=np.float32)
        query[0] = 1.0

        # d1: identical to query -> highest similarity
        d1_emb = query.copy()
        store.add("d1", "match", d1_emb)

        # d2: orthogonal -> low similarity
        d2_emb = np.zeros(8, dtype=np.float32)
        d2_emb[1] = 1.0
        store.add("d2", "ortho", d2_emb)

        # d3: partially aligned
        d3_emb = np.array([0.7, 0.7, 0, 0, 0, 0, 0, 0], dtype=np.float32)
        d3_emb /= np.linalg.norm(d3_emb)
        store.add("d3", "partial", d3_emb)

        results = store.search(query, top_k=3)
        assert len(results) == 3
        assert results[0].doc_id == "d1"
        assert results[0].score > results[1].score
        assert results[1].doc_id == "d3"

    def test_search_top_k_limits(self) -> None:
        store = self._make_store()
        for i in range(20):
            store.add(f"d{i}", f"doc {i}", self._random_unit(seed=i))
        results = store.search(self._random_unit(seed=99), top_k=5)
        assert len(results) == 5

    def test_search_empty_store(self) -> None:
        store = self._make_store()
        results = store.search(self._random_unit(), top_k=10)
        assert results == []

    def test_search_zero_query_returns_empty(self) -> None:
        store = self._make_store()
        store.add("d1", "a", self._random_unit())
        results = store.search(np.zeros(8, dtype=np.float32), top_k=10)
        assert results == []

    def test_get_all_embeddings(self) -> None:
        store = self._make_store()
        store.add("d1", "a", self._random_unit(seed=1))
        store.add("d2", "b", self._random_unit(seed=2))
        ids, matrix = store.get_all_embeddings()
        assert len(ids) == 2
        assert matrix.shape == (2, 8)

    def test_clear(self) -> None:
        store = self._make_store()
        store.add("d1", "a", self._random_unit())
        store.clear()
        assert store.size == 0
        assert store.get("d1") is None

    def test_update_embeddings(self) -> None:
        store = self._make_store()
        old_emb = self._random_unit(seed=1)
        store.add("d1", "a", old_emb)
        new_emb = self._random_unit(seed=99)
        store.update_embeddings(["d1"], new_emb.reshape(1, -1))
        doc = store.get("d1")
        assert doc is not None
        np.testing.assert_array_almost_equal(doc.embedding, new_emb)
