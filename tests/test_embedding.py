"""Tests for embedding model (mock mode)."""

from __future__ import annotations

import numpy as np

from phantom.config import EmbeddingSettings
from phantom.embedding.model import EmbeddingModel


class TestMockEmbedding:
    def test_mock_mode(self) -> None:
        settings = EmbeddingSettings(use_mock=True)
        model = EmbeddingModel(settings)
        assert model.is_mock

    def test_encode_shape(self) -> None:
        model = EmbeddingModel(EmbeddingSettings(use_mock=True))
        emb = model.encode(["hello", "world"])
        assert emb.shape == (2, 384)

    def test_encode_single_shape(self) -> None:
        model = EmbeddingModel(EmbeddingSettings(use_mock=True))
        emb = model.encode_single("hello")
        assert emb.shape == (384,)

    def test_deterministic_encoding(self) -> None:
        """Same text should produce the same mock embedding."""
        model = EmbeddingModel(EmbeddingSettings(use_mock=True))
        e1 = model.encode_single("test query")
        e2 = model.encode_single("test query")
        np.testing.assert_array_equal(e1, e2)

    def test_different_texts_different_embeddings(self) -> None:
        model = EmbeddingModel(EmbeddingSettings(use_mock=True))
        e1 = model.encode_single("hello")
        e2 = model.encode_single("world")
        assert not np.array_equal(e1, e2)

    def test_normalized_embeddings(self) -> None:
        model = EmbeddingModel(EmbeddingSettings(use_mock=True, normalize=True))
        emb = model.encode_single("test")
        norm = np.linalg.norm(emb)
        assert abs(norm - 1.0) < 1e-5

    def test_get_model_weights_returns_none_for_mock(self) -> None:
        model = EmbeddingModel(EmbeddingSettings(use_mock=True))
        assert model.get_model_weights() is None

    def test_set_model_weights_noop_for_mock(self) -> None:
        model = EmbeddingModel(EmbeddingSettings(use_mock=True))
        # Should not raise
        model.set_model_weights({"layer.weight": np.zeros((10, 10))})
