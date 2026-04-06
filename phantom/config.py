"""Pydantic settings for PHANTOM."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class SiloSettings(BaseModel):
    """Configuration for a single data silo."""

    silo_id: str
    name: str
    epsilon_budget: float = Field(default=10.0, gt=0, description="Total epsilon budget")
    delta: float = Field(default=1e-5, gt=0, lt=1, description="Delta parameter for (eps,delta)-DP")
    top_k: int = Field(default=10, ge=1, description="Local top-k retrieval per query")


class PrivacySettings(BaseModel):
    """Global differential privacy settings."""

    mechanism: str = Field(default="laplace", pattern="^(laplace|gaussian)$")
    sensitivity: float = Field(default=2.0, gt=0, description="L1 sensitivity for normalized embeddings")
    composition: str = Field(default="sequential", pattern="^(sequential|rdp)$")
    min_epsilon: float = Field(default=0.1, gt=0, description="Minimum per-query epsilon")
    max_epsilon: float = Field(default=5.0, gt=0, description="Maximum per-query epsilon")


class EmbeddingSettings(BaseModel):
    """Embedding model configuration."""

    model_name: str = Field(default="all-MiniLM-L6-v2", description="sentence-transformers model")
    dimension: int = Field(default=384, gt=0, description="Embedding dimension")
    use_mock: bool = Field(default=False, description="Use random embeddings for testing")
    normalize: bool = Field(default=True, description="L2-normalize embeddings")
    batch_size: int = Field(default=32, ge=1)


class FedAvgSettings(BaseModel):
    """Federated averaging configuration."""

    local_epochs: int = Field(default=3, ge=1, description="Local training epochs per round")
    learning_rate: float = Field(default=1e-4, gt=0)
    rounds: int = Field(default=5, ge=1, description="Number of FedAvg communication rounds")
    clip_norm: float = Field(default=1.0, gt=0, description="Gradient clipping norm")
    dp_noise_multiplier: float = Field(default=0.1, ge=0, description="DP-SGD noise multiplier")


class DatabaseSettings(BaseModel):
    """Database settings for privacy budget ledger."""

    url: str = Field(default="sqlite+aiosqlite:///phantom.db")


class PhantomConfig(BaseModel):
    """Top-level PHANTOM configuration."""

    silos: list[SiloSettings] = Field(default_factory=lambda: [
        SiloSettings(silo_id="medical", name="Medical Research"),
        SiloSettings(silo_id="legal", name="Legal Documents"),
        SiloSettings(silo_id="financial", name="Financial Reports"),
        SiloSettings(silo_id="engineering", name="Engineering Docs"),
        SiloSettings(silo_id="hr", name="HR Policies"),
    ])
    privacy: PrivacySettings = Field(default_factory=PrivacySettings)
    embedding: EmbeddingSettings = Field(default_factory=EmbeddingSettings)
    fedavg: FedAvgSettings = Field(default_factory=FedAvgSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    global_top_k: int = Field(default=10, ge=1, description="Final top-k after federated merge")
    data_dir: Path = Field(default=Path("./phantom_data"))

    def get_silo(self, silo_id: str) -> SiloSettings:
        for s in self.silos:
            if s.silo_id == silo_id:
                return s
        raise ValueError(f"Unknown silo: {silo_id}")
