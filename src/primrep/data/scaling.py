"""Shared training-only transform and Batch A synthetic slot storage."""

from dataclasses import dataclass

import numpy as np


def _real_rows(rows):
    x = np.asarray(rows, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 12 or not np.isfinite(x).all():
        raise ValueError("Expected finite unpadded geometry with shape (n, 12)")
    return x


@dataclass(frozen=True, eq=False)
class SharedStats:
    mean: np.ndarray
    scale: np.ndarray

    @classmethod
    def fit(cls, training_rows):
        """Pass each valid training box once, before any ordering or padding."""
        x = _real_rows(training_rows)
        if not len(x):
            raise ValueError("Cannot fit an empty training pool")
        mean = x.mean(axis=0)
        scale = x.std(axis=0, ddof=0)
        # A non-binary fraction can have a rounded mean even if every value agrees.
        constant = np.all(x == x[0], axis=0)
        mean[constant] = x[0, constant]
        scale[constant] = 1
        if np.any(scale == 0) or not np.isfinite(scale).all():
            raise ValueError("Unrepresentable scale for a nonconstant channel")
        mean.setflags(write=False)
        scale.setflags(write=False)
        return cls(mean, scale)

    def standardize(self, rows):
        return (_real_rows(rows) - self.mean) / self.scale

    def synthetic_slots(self, ordered_rows, k: int) -> tuple[np.ndarray, np.ndarray]:
        """Pack geometry and a separate existence flag. Caller supplies the row order."""
        z = self.standardize(ordered_rows)
        if k < len(z):
            raise ValueError("Refusing to truncate real boxes")
        z[:, :6] /= np.sqrt(3)
        z[:, 6:] /= np.sqrt(6)
        geometry = np.zeros((k, 12), dtype=np.float32)
        geometry[:len(z)] = z
        if not np.isfinite(geometry).all():
            raise ValueError("Geometry outside float32 range")
        return geometry, np.arange(k) < len(z)
