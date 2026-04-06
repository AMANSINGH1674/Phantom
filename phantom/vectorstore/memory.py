"""In-memory vector store using numpy. Drop-in replacement for Qdrant."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Document:
    """A document stored in the vector store."""

    doc_id: str
    content: str
    embedding: np.ndarray
    metadata: dict = field(default_factory=dict)


@dataclass
class SearchResult:
    """A single search result with similarity score."""

    doc_id: str
    content: str
    embedding: np.ndarray
    score: float
    metadata: dict = field(default_factory=dict)


class InMemoryVectorStore:
    """Numpy-based vector store with cosine similarity search."""

    def __init__(self, dimension: int = 384) -> None:
        self.dimension = dimension
        self._docs: dict[str, Document] = {}
        self._embeddings: np.ndarray | None = None
        self._doc_ids: list[str] = []
        self._dirty = True

    @property
    def size(self) -> int:
        return len(self._docs)

    def add(self, doc_id: str, content: str, embedding: np.ndarray, metadata: dict | None = None) -> None:
        if embedding.shape != (self.dimension,):
            raise ValueError(f"Expected dimension {self.dimension}, got {embedding.shape}")
        self._docs[doc_id] = Document(
            doc_id=doc_id,
            content=content,
            embedding=embedding,
            metadata=metadata or {},
        )
        self._dirty = True

    def add_batch(self, documents: list[Document]) -> None:
        for doc in documents:
            self._docs[doc.doc_id] = doc
        self._dirty = True

    def get(self, doc_id: str) -> Document | None:
        return self._docs.get(doc_id)

    def remove(self, doc_id: str) -> bool:
        if doc_id in self._docs:
            del self._docs[doc_id]
            self._dirty = True
            return True
        return False

    def _rebuild_index(self) -> None:
        if not self._dirty:
            return
        self._doc_ids = list(self._docs.keys())
        if self._doc_ids:
            self._embeddings = np.stack([self._docs[did].embedding for did in self._doc_ids])
            # L2 normalize for cosine similarity via dot product
            norms = np.linalg.norm(self._embeddings, axis=1, keepdims=True)
            norms = np.where(norms == 0, 1, norms)
            self._embeddings = self._embeddings / norms
        else:
            self._embeddings = None
        self._dirty = False

    def search(self, query_embedding: np.ndarray, top_k: int = 10) -> list[SearchResult]:
        if not self._docs:
            return []
        self._rebuild_index()
        assert self._embeddings is not None

        # Normalize query
        qnorm = np.linalg.norm(query_embedding)
        if qnorm == 0:
            return []
        q = query_embedding / qnorm

        # Cosine similarity via dot product (embeddings already normalized)
        scores = self._embeddings @ q
        k = min(top_k, len(self._doc_ids))
        if k == len(self._doc_ids):
            # No partitioning needed — take all and sort
            top_indices = np.argsort(-scores)[:k]
            return [
                SearchResult(
                    doc_id=self._docs[self._doc_ids[idx]].doc_id,
                    content=self._docs[self._doc_ids[idx]].content,
                    embedding=self._docs[self._doc_ids[idx]].embedding.copy(),
                    score=float(scores[idx]),
                    metadata=self._docs[self._doc_ids[idx]].metadata,
                )
                for idx in top_indices
            ]
        top_indices = np.argpartition(-scores, k)[:k]
        top_indices = top_indices[np.argsort(-scores[top_indices])]

        results = []
        for idx in top_indices:
            did = self._doc_ids[idx]
            doc = self._docs[did]
            results.append(SearchResult(
                doc_id=doc.doc_id,
                content=doc.content,
                embedding=doc.embedding.copy(),
                score=float(scores[idx]),
                metadata=doc.metadata,
            ))
        return results

    def get_all_embeddings(self) -> tuple[list[str], np.ndarray]:
        """Return all doc IDs and their embeddings as a matrix."""
        self._rebuild_index()
        if self._embeddings is None:
            return [], np.empty((0, self.dimension))
        return list(self._doc_ids), self._embeddings.copy()

    def update_embeddings(self, doc_ids: list[str], new_embeddings: np.ndarray) -> None:
        """Bulk update embeddings (used after FedAvg re-embedding)."""
        for i, did in enumerate(doc_ids):
            if did in self._docs:
                self._docs[did].embedding = new_embeddings[i]
        self._dirty = True

    def clear(self) -> None:
        self._docs.clear()
        self._embeddings = None
        self._doc_ids.clear()
        self._dirty = True
