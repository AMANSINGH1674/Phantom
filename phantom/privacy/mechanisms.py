"""Differential privacy noise mechanisms."""

from __future__ import annotations

import numpy as np


def laplace_noise(shape: tuple[int, ...], sensitivity: float, epsilon: float, rng: np.random.Generator | None = None) -> np.ndarray:
    """Generate Laplace noise for (epsilon)-DP.

    Lap(0, sensitivity/epsilon) per dimension.
    """
    if epsilon <= 0:
        raise ValueError(f"Epsilon must be positive, got {epsilon}")
    scale = sensitivity / epsilon
    gen = rng or np.random.default_rng()
    return gen.laplace(loc=0.0, scale=scale, size=shape).astype(np.float32)


def gaussian_noise(
    shape: tuple[int, ...],
    sensitivity: float,
    epsilon: float,
    delta: float = 1e-5,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Generate Gaussian noise for (epsilon,delta)-DP.

    sigma = sensitivity * sqrt(2 * ln(1.25/delta)) / epsilon
    """
    if epsilon <= 0:
        raise ValueError(f"Epsilon must be positive, got {epsilon}")
    if delta <= 0 or delta >= 1:
        raise ValueError(f"Delta must be in (0,1), got {delta}")
    sigma = sensitivity * np.sqrt(2 * np.log(1.25 / delta)) / epsilon
    gen = rng or np.random.default_rng()
    return gen.normal(loc=0.0, scale=sigma, size=shape).astype(np.float32)


def apply_noise_to_embedding(
    embedding: np.ndarray,
    mechanism: str,
    sensitivity: float,
    epsilon: float,
    delta: float = 1e-5,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Add DP noise to an embedding vector, projecting onto the tangent space.

    Naive approach: add noise then re-normalize. This leaks information through
    the pre-normalization magnitude (an adversary can infer the noise direction
    that was most aligned with the original embedding).

    Fix: project noise onto the tangent plane of the unit sphere at the
    embedding point, then retract back to the sphere. The projection removes
    the radial component, so the norm carries no signal about the original.
    """
    if mechanism == "laplace":
        noise = laplace_noise(embedding.shape, sensitivity, epsilon, rng)
    elif mechanism == "gaussian":
        noise = gaussian_noise(embedding.shape, sensitivity, epsilon, delta, rng)
    else:
        raise ValueError(f"Unknown mechanism: {mechanism}")

    # Ensure embedding is unit-normalized
    emb_norm = np.linalg.norm(embedding)
    if emb_norm == 0:
        return embedding
    unit_emb = embedding / emb_norm

    # Project noise onto tangent plane: remove the radial component
    # tangent_noise = noise - (noise · unit_emb) * unit_emb
    radial = np.dot(noise, unit_emb)
    tangent_noise = noise - radial * unit_emb

    # Apply tangent noise and retract to sphere
    noised = unit_emb + tangent_noise
    noised_norm = np.linalg.norm(noised)
    if noised_norm > 0:
        noised = noised / noised_norm
    return noised


def apply_noise_to_scores(
    scores: np.ndarray,
    mechanism: str,
    sensitivity: float,
    epsilon: float,
    delta: float = 1e-5,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Add DP noise to similarity scores. Sensitivity for cosine scores in [-1,1] is 2."""
    if mechanism == "laplace":
        noise = laplace_noise(scores.shape, sensitivity, epsilon, rng)
    elif mechanism == "gaussian":
        noise = gaussian_noise(scores.shape, sensitivity, epsilon, delta, rng)
    else:
        raise ValueError(f"Unknown mechanism: {mechanism}")
    return scores + noise
