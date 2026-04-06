"""SiloManager — orchestrates multiple data silos."""

from __future__ import annotations

import structlog

from phantom.config import PhantomConfig
from phantom.embedding.model import EmbeddingModel
from phantom.privacy.budget import BudgetPolicy, BudgetSnapshot
from phantom.silo.data_silo import DataSilo
from phantom.silo.sample_data import SAMPLE_DOCUMENTS

logger = structlog.get_logger()


class SiloManager:
    """Manages the lifecycle and access to all data silos."""

    def __init__(self, config: PhantomConfig) -> None:
        self.config = config
        self.silos: dict[str, DataSilo] = {}
        self.budget_policy = BudgetPolicy()
        self._embedding_model: EmbeddingModel | None = None

    @property
    def embedding_model(self) -> EmbeddingModel:
        if self._embedding_model is None:
            self._embedding_model = EmbeddingModel(self.config.embedding)
        return self._embedding_model

    def initialize(self) -> None:
        """Create all silos defined in config."""
        for silo_cfg in self.config.silos:
            silo = DataSilo(
                settings=silo_cfg,
                privacy_settings=self.config.privacy,
                embedding_model=self.embedding_model,
            )
            self.silos[silo_cfg.silo_id] = silo

            # Register with budget policy
            self.budget_policy.register_silo(
                silo_id=silo_cfg.silo_id,
                total_budget=silo_cfg.epsilon_budget,
                delta=silo_cfg.delta,
                composition=self.config.privacy.composition,
            )

        logger.info("silos.initialized", count=len(self.silos))

    def load_sample_data(self) -> dict[str, int]:
        """Load sample documents into each silo."""
        counts = {}
        for silo_id, silo in self.silos.items():
            docs = SAMPLE_DOCUMENTS.get(silo_id, [])
            if docs:
                count = silo.ingest(docs)
                counts[silo_id] = count
        logger.info("silos.sample_data_loaded", counts=counts)
        return counts

    def get_silo(self, silo_id: str) -> DataSilo:
        if silo_id not in self.silos:
            raise ValueError(f"Unknown silo: {silo_id}")
        return self.silos[silo_id]

    def active_silos(self) -> list[DataSilo]:
        """Return silos that still have privacy budget."""
        active_ids = self.budget_policy.active_silo_ids()
        return [self.silos[sid] for sid in active_ids if sid in self.silos]

    def all_budget_snapshots(self) -> list[BudgetSnapshot]:
        return self.budget_policy.all_snapshots()

    def get_silo_ids(self) -> list[str]:
        return list(self.silos.keys())

    def total_documents(self) -> int:
        return sum(s.doc_count for s in self.silos.values())
