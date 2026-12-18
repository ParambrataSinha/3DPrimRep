"""Batch B P1 on unpadded, equal-cardinality synthetic pairs."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np
from scipy.spatial.distance import cdist

from primrep.data.scaling import SharedStats
from primrep.geometry.boxes import Box
from primrep.orderings import ScalarOrder


def _corners(boxes: Mapping[int, Box]) -> np.ndarray:
    if not boxes:
        raise ValueError("An empty shape has no corner sample")
    return np.concatenate([box.corners() for box in boxes.values()])


def corner_chamfer(a: Mapping[int, Box], b: Mapping[int, Box]) -> float:
    """Average the two directed means. Each box contributes eight points."""
    distances = cdist(_corners(a), _corners(b), metric="euclidean")
    return float((distances.min(axis=0).mean() + distances.min(axis=1).mean()) / 2)


@dataclass(frozen=True)
class Ties:
    gaps: tuple[float, ...]
    exact_count: int
    near_count: int

    @property
    def exact_fraction(self) -> float | None:
        return self.exact_count / len(self.gaps) if self.gaps else None

    @property
    def near_fraction(self) -> float | None:
        return self.near_count / len(self.gaps) if self.gaps else None


def synthetic_ties(order: ScalarOrder, boxes: Mapping[int, Box]) -> Ties:
    """Use original primary keys. The 1% threshold never participates in sorting."""
    keys = np.asarray(order.primary)
    if keys.size < 2:
        return Ties((), 0, 0)
    if order.rule == "volume":
        scale = np.maximum(keys[:-1], keys[1:])
    else:
        axis = "xyz".index(order.rule)
        scale = np.ptp(_corners(boxes)[:, axis])
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError("Degenerate world-space extent")
    exact = keys[:-1] == keys[1:]
    gaps = np.abs(np.diff(keys)) / scale
    near = (gaps > 0) & (gaps <= 0.01)
    return Ties(tuple(map(float, gaps)), int(exact.sum()), int(near.sum()))


def weighted_geometry(stats: SharedStats, rows: np.ndarray) -> np.ndarray:
    """Float64 reference for the Batch A transform, before float32 storage."""
    return stats.standardize(rows) / np.sqrt([3] * 6 + [6] * 6)


@dataclass(frozen=True)
class Distortion:
    shape_distance: float
    representation_distance: float

    @property
    def ratio(self) -> float | None:
        return self.representation_distance / self.shape_distance if self.shape_distance else None

    @property
    def status(self) -> str:
        if self.shape_distance:
            return "valid"
        return "identical" if self.representation_distance == 0 else "disagreement"


def distortion(a: np.ndarray, b: np.ndarray, shape_distance: float) -> Distortion:
    """Compare two real-only rows of slots using their shared precomputed CD."""
    x, y = (np.asarray(rows, dtype=np.float64) for rows in (a, b))
    if x.shape != y.shape or x.ndim != 2 or not len(x) or x.shape[1] != 12:
        raise ValueError("Expected equal nonempty sets of real slots with 12 channels")
    if not np.isfinite(shape_distance) or shape_distance < 0:
        raise ValueError("Invalid shape distance")
    distance = float(np.linalg.norm((x - y).ravel()))
    if not np.isfinite(distance):
        raise ValueError("Invalid representation distance")
    return Distortion(shape_distance, distance)


def summarize(pairs: Iterable[Distortion]) -> dict:
    counts = {"valid": 0, "identical": 0, "disagreement": 0}
    valid = []
    for pair in pairs:
        counts[pair.status] += 1
        if pair.ratio is not None:
            valid.append(pair.ratio)
    median, p95 = (
        np.percentile(valid, [50, 95], method="linear").tolist()
        if valid else (None, None)
    )
    return {**counts, "median": median, "p95": p95}
