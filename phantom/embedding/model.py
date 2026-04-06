"""Embedding model wrapper — sentence-transformers with mock fallback."""

from __future__ import annotations

import hashlib
import struct
from typing import TYPE_CHECKING

import numpy as np

from phantom.config import EmbeddingSettings

if TYPE_CHECKING:
    pass


class EmbeddingModel:
    """Wraps sentence-transformers with a deterministic mock fallback for testing."""

    def __init__(self, settings: EmbeddingSettings | None = None) -> None:
        self.settings = settings or EmbeddingSettings()
        self._model = None

        if not self.settings.use_mock:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.settings.model_name)
                actual_dim = self._model.get_sentence_embedding_dimension()
                if actual_dim != self.settings.dimension:
                    self.settings.dimension = actual_dim
            except ImportError:
                self._model = None

    @property
    def dimension(self) -> int:
        return self.settings.dimension

    @property
    def is_mock(self) -> bool:
        return self._model is None

    def encode(self, texts: list[str]) -> np.ndarray:
        """Encode a batch of texts to embeddings. Shape: (N, dim)."""
        if self._model is not None:
            embeddings = self._model.encode(
                texts,
                batch_size=self.settings.batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
            )
            if self.settings.normalize:
                norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
                norms = np.where(norms == 0, 1, norms)
                embeddings = embeddings / norms
            return embeddings

        # Deterministic mock: hash-based pseudo-random embeddings
        embeddings = np.zeros((len(texts), self.settings.dimension), dtype=np.float32)
        for i, text in enumerate(texts):
            embeddings[i] = self._mock_embed(text)
        return embeddings

    def encode_single(self, text: str) -> np.ndarray:
        """Encode a single text. Shape: (dim,)."""
        return self.encode([text])[0]

    def _mock_embed(self, text: str) -> np.ndarray:
        """Deterministic pseudo-random embedding from text hash."""
        h = hashlib.sha256(text.encode()).digest()
        # Use hash bytes to seed numpy RNG for reproducibility
        seed = struct.unpack("<I", h[:4])[0]
        rng = np.random.RandomState(seed)
        vec = rng.randn(self.settings.dimension).astype(np.float32)
        if self.settings.normalize:
            vec /= np.linalg.norm(vec)
        return vec

    def get_model_weights(self) -> dict[str, np.ndarray] | None:
        """Extract model weights for FedAvg. Returns None for mock."""
        if self._model is None:
            return None
        state = {}
        for name, param in self._model[0].auto_model.named_parameters():
            state[name] = param.detach().cpu().numpy()
        return state

    def set_model_weights(self, weights: dict[str, np.ndarray]) -> None:
        """Load weights into model after FedAvg aggregation."""
        if self._model is None:
            return
        import torch
        for name, param in self._model[0].auto_model.named_parameters():
            if name in weights:
                param.data = torch.from_numpy(weights[name]).to(param.device)
