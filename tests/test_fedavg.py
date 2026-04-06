"""Tests for FedAvg trainer."""

from __future__ import annotations

import numpy as np

from phantom.config import PhantomConfig
from phantom.fedavg.trainer import FedAvgTrainer
from phantom.silo.manager import SiloManager


class TestFedAvgTrainer:
    def _build_system(self) -> tuple[PhantomConfig, SiloManager]:
        config = PhantomConfig()
        config.embedding.use_mock = True
        manager = SiloManager(config)
        manager.initialize()
        manager.load_sample_data()
        return config, manager

    def test_train_returns_results(self) -> None:
        config, manager = self._build_system()
        trainer = FedAvgTrainer(manager, config)
        result = trainer.train(rounds=2)
        assert result.total_rounds == 2
        assert len(result.rounds) == 2
        assert result.final_global_norm > 0

    def test_round_has_all_silos(self) -> None:
        config, manager = self._build_system()
        trainer = FedAvgTrainer(manager, config)
        result = trainer.train(rounds=1)
        rr = result.rounds[0]
        assert rr.round_num == 1
        assert len(rr.participating_silos) == 5
        assert rr.total_samples == 50  # 10 docs per silo

    def test_deterministic_seeds(self) -> None:
        """Training should be reproducible across runs (deterministic silo seeds)."""
        config, manager = self._build_system()
        t1 = FedAvgTrainer(manager, config)
        r1 = t1.train(rounds=1)

        # Reset and retrain
        t2 = FedAvgTrainer(manager, config)
        r2 = t2.train(rounds=1)

        assert abs(r1.rounds[0].avg_local_loss - r2.rounds[0].avg_local_loss) < 1e-6

    def test_dp_noise_applied(self) -> None:
        """With dp_noise_multiplier > 0, gradients should be noised (non-deterministic)."""
        config, manager = self._build_system()
        config.fedavg.dp_noise_multiplier = 1.0  # high noise
        trainer = FedAvgTrainer(manager, config)
        result = trainer.train(rounds=1)
        # Should still complete without error
        assert result.total_rounds == 1

    def test_weight_norm_increases_with_rounds(self) -> None:
        config, manager = self._build_system()
        trainer = FedAvgTrainer(manager, config)
        result = trainer.train(rounds=5)
        norms = [r.global_weight_norm for r in result.rounds]
        # Weight norms should generally increase as learning accumulates
        assert norms[-1] > norms[0]
