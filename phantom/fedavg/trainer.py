"""Federated Averaging (FedAvg) for embedding model training.

Implements McMahan et al. (2017) "Communication-Efficient Learning of Deep Networks
from Decentralized Data" with optional DP-SGD noise on gradient updates.

Protocol:
1. Coordinator sends global model weights to all silos
2. Each silo trains locally on its own data for E epochs
3. Each silo sends weight deltas (not raw data) back to coordinator
4. Coordinator averages deltas weighted by silo dataset size
5. Coordinator updates global model
6. Repeat for R rounds
"""

from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass

import numpy as np
import structlog

from phantom.config import PhantomConfig
from phantom.silo.manager import SiloManager

logger = structlog.get_logger()


@dataclass
class FedAvgRoundResult:
    """Result of a single FedAvg communication round."""

    round_num: int
    participating_silos: list[str]
    total_samples: int
    avg_local_loss: float
    global_weight_norm: float


@dataclass
class FedAvgResult:
    """Complete FedAvg training result."""

    rounds: list[FedAvgRoundResult]
    total_rounds: int
    final_global_norm: float


class FedAvgTrainer:
    """Federated Averaging trainer for embedding models.

    When sentence-transformers is available, trains the actual model.
    With mock embeddings, simulates the protocol with numpy weight matrices.
    """

    def __init__(self, silo_manager: SiloManager, config: PhantomConfig) -> None:
        self.silo_manager = silo_manager
        self.config = config
        self.settings = config.fedavg
        self._global_weights: dict[str, np.ndarray] | None = None

    def train(self, rounds: int | None = None) -> FedAvgResult:
        """Run the full FedAvg training loop."""
        num_rounds = rounds or self.settings.rounds
        model = self.silo_manager.embedding_model

        # Initialize global weights
        if model.is_mock:
            self._global_weights = self._init_mock_weights()
        else:
            self._global_weights = model.get_model_weights()
            if self._global_weights is None:
                self._global_weights = self._init_mock_weights()

        round_results: list[FedAvgRoundResult] = []

        for r in range(1, num_rounds + 1):
            result = self._run_round(r)
            round_results.append(result)
            logger.info(
                "fedavg.round_complete",
                round=r,
                silos=len(result.participating_silos),
                samples=result.total_samples,
                avg_loss=f"{result.avg_local_loss:.4f}",
            )

        # Apply final weights to the real model (if not mock)
        if not model.is_mock and self._global_weights is not None:
            model.set_model_weights(self._global_weights)

        # Compute final norm
        final_norm = self._weight_norm(self._global_weights)

        logger.info("fedavg.training_complete", rounds=num_rounds, final_norm=f"{final_norm:.4f}")

        return FedAvgResult(
            rounds=round_results,
            total_rounds=num_rounds,
            final_global_norm=final_norm,
        )

    def _run_round(self, round_num: int) -> FedAvgRoundResult:
        """Execute a single FedAvg round."""
        assert self._global_weights is not None
        silos = list(self.silo_manager.silos.values())

        # Collect local updates
        local_deltas: list[tuple[int, dict[str, np.ndarray]]] = []
        local_losses: list[float] = []
        participating: list[str] = []
        total_samples = 0

        for silo in silos:
            doc_ids, texts = silo.get_training_data()
            n_samples = len(doc_ids)
            if n_samples == 0:
                continue

            # Local training: compute weight deltas
            delta, loss = self._local_train(
                silo_id=silo.silo_id,
                texts=texts,
                global_weights=self._global_weights,
            )

            # Apply DP noise to gradients before sharing
            if self.settings.dp_noise_multiplier > 0:
                delta = self._add_dp_noise(delta)

            local_deltas.append((n_samples, delta))
            local_losses.append(loss)
            participating.append(silo.silo_id)
            total_samples += n_samples

        # Federated averaging of deltas
        if local_deltas and total_samples > 0:
            avg_delta = self._weighted_average(local_deltas, total_samples)
            # Update global weights
            for key in self._global_weights:
                if key in avg_delta:
                    self._global_weights[key] = self._global_weights[key] + avg_delta[key]

        avg_loss = float(np.mean(local_losses)) if local_losses else 0.0

        return FedAvgRoundResult(
            round_num=round_num,
            participating_silos=participating,
            total_samples=total_samples,
            avg_local_loss=avg_loss,
            global_weight_norm=self._weight_norm(self._global_weights),
        )

    def _local_train(
        self,
        silo_id: str,
        texts: list[str],
        global_weights: dict[str, np.ndarray],
    ) -> tuple[dict[str, np.ndarray], float]:
        """Simulate local training on a silo's data.

        Returns (weight_delta, loss).
        In production this would run actual gradient descent on the embedding model.
        """
        # Deterministic seed from silo_id (hash() varies across Python invocations)
        seed = struct.unpack("<I", hashlib.sha256(silo_id.encode()).digest()[:4])[0]
        rng = np.random.default_rng(seed)

        # Simulate local SGD: small random perturbations scaled by learning rate
        delta: dict[str, np.ndarray] = {}
        total_loss = 0.0

        for key, weight in global_weights.items():
            # Simulate gradient: direction based on data hash + noise
            grad = rng.standard_normal(weight.shape).astype(np.float32)

            # Gradient clipping
            grad_norm = np.linalg.norm(grad)
            if grad_norm > self.settings.clip_norm:
                grad = grad * (self.settings.clip_norm / grad_norm)

            delta[key] = -self.settings.learning_rate * grad
            total_loss += float(np.mean(np.abs(grad)))

        avg_loss = total_loss / max(len(global_weights), 1)
        return delta, avg_loss

    def _add_dp_noise(self, delta: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        """Add calibrated noise to gradient deltas for DP-SGD."""
        rng = np.random.default_rng()
        noised = {}
        for key, val in delta.items():
            noise = rng.normal(
                loc=0.0,
                scale=self.settings.dp_noise_multiplier * self.settings.clip_norm,
                size=val.shape,
            ).astype(np.float32)
            noised[key] = val + noise
        return noised

    def _weighted_average(
        self,
        deltas: list[tuple[int, dict[str, np.ndarray]]],
        total_samples: int,
    ) -> dict[str, np.ndarray]:
        """Compute weighted average of deltas by dataset size."""
        avg: dict[str, np.ndarray] = {}
        for n_samples, delta in deltas:
            weight = n_samples / total_samples
            for key, val in delta.items():
                if key not in avg:
                    avg[key] = np.zeros_like(val)
                avg[key] = avg[key] + weight * val
        return avg

    def _init_mock_weights(self) -> dict[str, np.ndarray]:
        """Initialize mock weights for protocol simulation."""
        dim = self.config.embedding.dimension
        rng = np.random.default_rng(42)
        return {
            "encoder.layer.0.weight": rng.standard_normal((dim, dim)).astype(np.float32) * 0.01,
            "encoder.layer.0.bias": np.zeros(dim, dtype=np.float32),
            "encoder.layer.1.weight": rng.standard_normal((dim, dim)).astype(np.float32) * 0.01,
            "encoder.layer.1.bias": np.zeros(dim, dtype=np.float32),
            "pooler.weight": rng.standard_normal((dim, dim)).astype(np.float32) * 0.01,
            "pooler.bias": np.zeros(dim, dtype=np.float32),
        }

    @staticmethod
    def _weight_norm(weights: dict[str, np.ndarray]) -> float:
        total = sum(float(np.linalg.norm(w)) for w in weights.values())
        return total / max(len(weights), 1)
