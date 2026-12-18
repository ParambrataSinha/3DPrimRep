"""Exact uniform finite-prior FM posterior for small float64 reference pools."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Posterior:
    weights: np.ndarray
    mean: np.ndarray
    iv: np.ndarray

    @property
    def effective_size(self):
        return 1 / np.sum(self.weights**2, axis=-1)

    @property
    def peak_weight(self):
        return self.weights.max(axis=-1)


def posterior(references, states, time: float) -> Posterior:
    """Condition on (..., D) noisy states using N equally likely (N, D) endpoints."""
    r = np.asarray(references, dtype=np.float64)
    y = np.asarray(states, dtype=np.float64)
    if r.ndim != 2 or not r.size or not y.size or y.ndim == 0 or y.shape[-1] != r.shape[1]:
        raise ValueError("Expected nonempty (N, D) references and (..., D) states")
    if not np.isfinite(r).all() or not np.isfinite(y).all():
        raise ValueError("Nonfinite reference or state")
    if not np.isscalar(time) or not 0 <= time < 1:
        raise ValueError("Expected 0 <= time < 1")

    noise = 1.0 - time
    try:
        with np.errstate(over="raise", divide="raise", invalid="raise", under="ignore"):
            diff = (y[..., None, :] - time * r) / noise
            log_weights = -0.5 * np.sum(diff**2, axis=-1)
            shifted = log_weights - log_weights.max(axis=-1, keepdims=True)
            weights = np.exp(shifted)
            weights /= weights.sum(axis=-1, keepdims=True)
            # Offset first so identical endpoints give exactly zero scatter.
            offsets = r - r[0]
            average = np.sum(weights[..., None] * offsets, axis=-2)
            residuals = offsets - average[..., None, :]
            trace = np.sum(weights * np.sum(residuals**2, axis=-1), axis=-1)
            mean = r[0] + average
            iv = trace / noise**2
    except FloatingPointError as exc:
        raise ValueError("Nonfinite posterior calculation") from exc
    if not all(np.isfinite(v).all() for v in (weights, mean, iv)):
        raise ValueError("Nonfinite posterior output")
    return Posterior(weights, mean, iv)
