"""DataSilo — an isolated data partition with its own vector store and privacy accounting."""

from __future__ import annotations

import hashlib

import numpy as np
import structlog

from phantom.config import PrivacySettings, SiloSettings
from phantom.embedding.model import EmbeddingModel
from phantom.privacy.accountant import PrivacyAccountant
from phantom.privacy.mechanisms import apply_noise_to_embedding
from phantom.vectorstore.memory import InMemoryVectorStore, SearchResult

logger = structlog.get_logger()


class NoisedSearchResult:
    """Search result with noised embedding — the only thing that leaves a silo."""

    __slots__ = ("doc_id", "silo_id", "noised_embedding", "score", "content_hash")

    def __init__(
        self,
        doc_id: str,
        silo_id: str,
        noised_embedding: np.ndarray,
        score: float,
        content_hash: str,
    ) -> None:
        self.doc_id = doc_id
        self.silo_id = silo_id
        self.noised_embedding = noised_embedding
        self.score = score
        self.content_hash = content_hash


class DataSilo:
    """A single isolated data silo.

    Each silo owns:
    - A vector store (documents + embeddings)
    - An embedding model (can be shared or per-silo for FedAvg)
    - A privacy accountant tracking epsilon consumption

    Data never leaves the silo. Only noised embeddings are returned.
    """

    def __init__(
        self,
        settings: SiloSettings,
        privacy_settings: PrivacySettings,
        embedding_model: EmbeddingModel,
    ) -> None:
        self.settings = settings
        self.privacy_settings = privacy_settings
        self.silo_id = settings.silo_id
        self.name = settings.name
        self.embedding_model = embedding_model
        self.store = InMemoryVectorStore(dimension=embedding_model.dimension)
        self.accountant = PrivacyAccountant(
            silo_id=settings.silo_id,
            total_budget=settings.epsilon_budget,
            delta=settings.delta,
            composition=privacy_settings.composition,
        )

    @property
    def doc_count(self) -> int:
        return self.store.size

    def ingest(self, documents: list[dict[str, str]]) -> int:
        """Ingest documents into the silo's vector store.

        Each dict must have 'id' and 'content' keys.
        """
        texts = [d["content"] for d in documents]
        embeddings = self.embedding_model.encode(texts)

        for i, doc in enumerate(documents):
            self.store.add(
                doc_id=doc["id"],
                content=doc["content"],
                embedding=embeddings[i],
                metadata={"silo_id": self.silo_id},
            )

        logger.info("silo.ingested", silo_id=self.silo_id, count=len(documents))
        return len(documents)

    def local_search(
        self,
        query_embedding: np.ndarray,
        query_id: str,
        epsilon: float,
        top_k: int | None = None,
    ) -> list[NoisedSearchResult]:
        """Search locally and return noised results.

        This is the ONLY way data leaves the silo — as noised embeddings.
        Raw document content NEVER leaves.
        """
        k = top_k or self.settings.top_k

        # Check budget
        if not self.accountant.can_spend(epsilon):
            logger.warning(
                "silo.budget_exceeded",
                silo_id=self.silo_id,
                requested=epsilon,
                remaining=self.accountant.remaining,
            )
            return []

        # Local search (no noise — internal operation)
        results: list[SearchResult] = self.store.search(query_embedding, top_k=k)
        if not results:
            return []

        # Record budget spend
        if not self.accountant.spend(query_id, epsilon, self.privacy_settings.mechanism):
            return []

        # Apply noise to embeddings before they leave the silo
        rng = np.random.default_rng()
        noised_results = []
        for r in results:
            noised_emb = apply_noise_to_embedding(
                r.embedding,
                mechanism=self.privacy_settings.mechanism,
                sensitivity=self.privacy_settings.sensitivity,
                epsilon=epsilon,
                delta=self.settings.delta,
                rng=rng,
            )
            # Content hash allows deduplication without exposing content
            content_hash = hashlib.sha256(r.content.encode()).hexdigest()[:16]

            noised_results.append(NoisedSearchResult(
                doc_id=r.doc_id,
                silo_id=self.silo_id,
                noised_embedding=noised_emb,
                score=r.score,  # original score stays for local ranking reference
                content_hash=content_hash,
            ))

        logger.info(
            "silo.search_complete",
            silo_id=self.silo_id,
            results=len(noised_results),
            epsilon_spent=epsilon,
            budget_remaining=self.accountant.remaining,
        )
        return noised_results

    def get_document_content(self, doc_id: str) -> str | None:
        """Retrieve document content — only callable locally within the silo."""
        doc = self.store.get(doc_id)
        return doc.content if doc else None

    def get_training_data(self) -> tuple[list[str], list[str]]:
        """Get (doc_ids, texts) for local FedAvg training. Data stays local."""
        doc_ids, _ = self.store.get_all_embeddings()
        texts = []
        for did in doc_ids:
            doc = self.store.get(did)
            texts.append(doc.content if doc else "")
        return doc_ids, texts
