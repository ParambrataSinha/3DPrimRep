"""Batch B P3. Padding and existence contribute no geometric observations."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Dispersion:
    within: float
    total: float

    @property
    def score(self) -> float | None:
        return 1 - self.within / self.total if self.total else None


@dataclass(frozen=True)
class Consistency:
    counts: tuple[int, ...]
    low_support: tuple[int, ...]
    overall: Dispersion
    center: Dispersion
    lengths: Dispersion
    rotation: Dispersion


def _scatter(rows: np.ndarray) -> np.ndarray:
    """Per-channel sum of squared deviations, exactly zero for constant inputs."""
    if len(rows) < 2:
        return np.zeros(rows.shape[-1])
    shifted = rows - rows[0]
    return np.sum((shifted - shifted.mean(axis=0)) ** 2, axis=0)


def slot_consistency(geometry: np.ndarray, mask: np.ndarray) -> Consistency:
    """Pool real observations and retain the support of each zero-based slot."""
    x = np.asarray(geometry, dtype=np.float64)
    valid = np.asarray(mask)
    if x.ndim != 3 or x.shape[2] != 12 or valid.shape != x.shape[:2] or valid.dtype != bool:
        raise ValueError("Expected (shapes, slots, 12) geometry and a boolean slot mask")
    real = x[valid]
    if not np.isfinite(real).all():
        raise ValueError("Nonfinite real geometry")
    counts = valid.sum(axis=0)
    within = np.zeros(12)
    for k in np.flatnonzero(counts >= 2):
        within += _scatter(x[valid[:, k], k])
    total = _scatter(real)

    def block(channels):
        return Dispersion(float(within[channels].sum()), float(total[channels].sum()))

    return Consistency(
        counts=tuple(map(int, counts)),
        low_support=tuple(map(int, np.flatnonzero(counts < 2))),
        overall=block(slice(None)),
        center=block(slice(0, 3)),
        lengths=block(slice(3, 6)),
        rotation=block(slice(6, 12)),
    )
