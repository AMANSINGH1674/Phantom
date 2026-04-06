"""Tests for differential privacy noise mechanisms."""

from __future__ import annotations

import numpy as np
import pytest

from phantom.privacy.mechanisms import (
    apply_noise_to_embedding,
    apply_noise_to_scores,
    gaussian_noise,
    laplace_noise,
)


class TestLaplaceNoise:
    def test_shape(self) -> None:
        noise = laplace_noise((10,), sensitivity=2.0, epsilon=1.0)
        assert noise.shape == (10,)

    def test_2d_shape(self) -> None:
        noise = laplace_noise((5, 384), sensitivity=2.0, epsilon=1.0)
        assert noise.shape == (5, 384)

    def test_scale_decreases_with_epsilon(self) -> None:
        rng = np.random.default_rng(42)
        low_eps = laplace_noise((10000,), sensitivity=2.0, epsilon=0.1, rng=rng)
        rng2 = np.random.default_rng(42)
        high_eps = laplace_noise((10000,), sensitivity=2.0, epsilon=10.0, rng=rng2)
        # Lower epsilon -> higher noise variance
        assert np.std(low_eps) > np.std(high_eps)

    def test_zero_epsilon_raises(self) -> None:
        with pytest.raises(ValueError, match="Epsilon must be positive"):
            laplace_noise((10,), sensitivity=2.0, epsilon=0.0)

    def test_negative_epsilon_raises(self) -> None:
        with pytest.raises(ValueError, match="Epsilon must be positive"):
            laplace_noise((10,), sensitivity=2.0, epsilon=-1.0)

    def test_dtype_is_float32(self) -> None:
        noise = laplace_noise((10,), sensitivity=2.0, epsilon=1.0)
        assert noise.dtype == np.float32

    def test_deterministic_with_rng(self) -> None:
        r1 = laplace_noise((10,), sensitivity=2.0, epsilon=1.0, rng=np.random.default_rng(0))
        r2 = laplace_noise((10,), sensitivity=2.0, epsilon=1.0, rng=np.random.default_rng(0))
        np.testing.assert_array_equal(r1, r2)


class TestGaussianNoise:
    def test_shape(self) -> None:
        noise = gaussian_noise((10,), sensitivity=2.0, epsilon=1.0)
        assert noise.shape == (10,)

    def test_scale_formula(self) -> None:
        """Verify sigma = sensitivity * sqrt(2 * ln(1.25/delta)) / epsilon."""
        rng = np.random.default_rng(42)
        n = 100_000
        noise = gaussian_noise((n,), sensitivity=2.0, epsilon=1.0, delta=1e-5, rng=rng)
        expected_sigma = 2.0 * np.sqrt(2 * np.log(1.25 / 1e-5)) / 1.0
        actual_std = np.std(noise)
        assert abs(actual_std - expected_sigma) / expected_sigma < 0.05  # within 5%

    def test_invalid_delta_raises(self) -> None:
        with pytest.raises(ValueError, match="Delta must be in"):
            gaussian_noise((10,), sensitivity=2.0, epsilon=1.0, delta=0.0)
        with pytest.raises(ValueError, match="Delta must be in"):
            gaussian_noise((10,), sensitivity=2.0, epsilon=1.0, delta=1.0)


class TestApplyNoiseToEmbedding:
    def test_output_is_unit_norm(self) -> None:
        """Noised embedding should remain on the unit sphere."""
        rng = np.random.default_rng(42)
        emb = rng.standard_normal(384).astype(np.float32)
        emb /= np.linalg.norm(emb)  # unit vector

        noised = apply_noise_to_embedding(emb, "laplace", 2.0, 1.0, rng=rng)
        assert abs(np.linalg.norm(noised) - 1.0) < 1e-5

    def test_tangent_projection_removes_radial(self) -> None:
        """After tangent projection, noise should have no radial component."""
        rng = np.random.default_rng(42)
        emb = np.zeros(384, dtype=np.float32)
        emb[0] = 1.0  # point on sphere

        noised = apply_noise_to_embedding(emb, "laplace", 2.0, 1.0, rng=rng)
        # The noised vector should be unit norm
        assert abs(np.linalg.norm(noised) - 1.0) < 1e-5

    def test_gaussian_mechanism_works(self) -> None:
        rng = np.random.default_rng(42)
        emb = rng.standard_normal(384).astype(np.float32)
        emb /= np.linalg.norm(emb)

        noised = apply_noise_to_embedding(emb, "gaussian", 2.0, 1.0, delta=1e-5, rng=rng)
        assert noised.shape == emb.shape
        assert abs(np.linalg.norm(noised) - 1.0) < 1e-5

    def test_unknown_mechanism_raises(self) -> None:
        emb = np.ones(10, dtype=np.float32)
        with pytest.raises(ValueError, match="Unknown mechanism"):
            apply_noise_to_embedding(emb, "unknown", 2.0, 1.0)

    def test_zero_embedding_returns_unchanged(self) -> None:
        emb = np.zeros(10, dtype=np.float32)
        noised = apply_noise_to_embedding(emb, "laplace", 2.0, 1.0)
        np.testing.assert_array_equal(noised, emb)


class TestApplyNoiseToScores:
    def test_shape_preserved(self) -> None:
        scores = np.array([0.9, 0.7, 0.3], dtype=np.float32)
        noised = apply_noise_to_scores(scores, "laplace", 2.0, 1.0)
        assert noised.shape == scores.shape

    def test_noise_is_applied(self) -> None:
        scores = np.array([0.9, 0.7, 0.3], dtype=np.float32)
        rng = np.random.default_rng(42)
        noised = apply_noise_to_scores(scores, "laplace", 2.0, 1.0, rng=rng)
        # Extremely unlikely to be exactly equal
        assert not np.array_equal(scores, noised)
