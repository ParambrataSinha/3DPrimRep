"""Float64 synthetic geometry. No executor-specific repair or threshold policy."""

from dataclasses import dataclass
from itertools import permutations, product

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist


_SIGNS = np.array(list(product((-1, 1), repeat=3)))
# Exactly the orientation-preserving signed permutations of the three axes.
PROPER_RELABELINGS = tuple(
    q
    for perm in permutations(range(3))
    for signs in _SIGNS
    if np.linalg.det(q := np.eye(3)[:, perm] * signs) > 0
)
for _q in PROPER_RELABELINGS:
    _q.setflags(write=False)


@dataclass(frozen=True, eq=False)
class Box:
    center: np.ndarray
    lengths: np.ndarray
    frame: np.ndarray

    def __post_init__(self):
        for name, shape in (("center", (3,)), ("lengths", (3,)), ("frame", (3, 3))):
            value = np.array(getattr(self, name), dtype=np.float64, copy=True)
            if value.shape != shape or not np.isfinite(value).all():
                raise ValueError(f"Expected finite {name} of shape {shape}")
            value.setflags(write=False)
            object.__setattr__(self, name, value)
        if np.any(self.lengths <= 0):
            raise ValueError("Full side lengths must be positive")
        # Roundoff only for constructed float64 fixtures. Never repair a frame.
        gram = self.frame.T @ self.frame
        if np.linalg.det(self.frame) <= 0 or not np.allclose(
            gram, np.eye(3), rtol=0, atol=64 * np.finfo(np.float64).eps
        ):
            raise ValueError("Expected a proper orthonormal synthetic frame")

    def corners(self) -> np.ndarray:
        return self.center + (_SIGNS * (self.lengths / 2)) @ self.frame.T

    def features(self) -> np.ndarray:
        """Twelve geometric channels, with rotation columns in column order."""
        return np.concatenate((self.center, self.lengths, self.frame[:, 0], self.frame[:, 1]))


def corner_error(a: Box, b: Box) -> float:
    """Largest paired displacement after a one-to-one assignment of eight corners."""
    distances = cdist(a.corners(), b.corners())
    rows, cols = linear_sum_assignment(distances)
    return float(distances[rows, cols].max())


def canonicalize(box: Box) -> tuple[Box, np.ndarray]:
    """Return the closest-to-identity representative and its relabelling Q."""
    def key(q):
        frame = box.frame @ q
        return (-np.trace(frame), *frame.flat)

    q = min(PROPER_RELABELINGS, key=key)
    canonical = Box(box.center, np.abs(q).T @ box.lengths, box.frame @ q)
    if corner_error(box, canonical) > 1e-9 * box.lengths.max():
        raise ValueError("Canonicalisation changed the synthetic corner set")
    return canonical, q
