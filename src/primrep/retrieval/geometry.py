"""Float64 geometry for E-WP03-001. Inputs are unpadded, accepted boxes."""

from functools import lru_cache

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from scipy.stats import qmc


@lru_cache(maxsize=1)
def _sobol():
    # 512 face blocks cover 51 boxes. Face prefixes are shared across budgets.
    points = qmc.Sobol(d=2, scramble=True, seed=31003).random_base2(19)
    return points.reshape(512, 1024, 2) - .5


def surface(boxes, budget=512):
    ordered = sorted(boxes, key=lambda box: tuple(box.features()))
    if not ordered or budget not in (512, 1024) or len(ordered) > 51:
        raise ValueError("Unexpected chair or sampling budget")
    centres = np.stack([b.center for b in ordered])
    frames = np.stack([b.frame for b in ordered])
    sides = np.stack([b.lengths for b in ordered])
    transverse = np.array([[1, 2], [0, 2], [0, 1]])
    areas = np.repeat(sides[:, transverse].prod(axis=2).ravel(), 2)
    quotas = areas / areas.sum() * budget
    counts = np.floor(quotas).astype(int)
    remaining = budget - counts.sum()
    counts[np.argsort(counts - quotas, kind="stable")[:remaining]] += 1
    faces = np.repeat(np.arange(len(counts)), counts)
    box, side = divmod(faces, 6)
    axis, positive = divmod(side, 2)
    offset = np.arange(budget) - (counts.cumsum() - counts)[faces]
    rows = np.arange(budget)
    local = np.empty((budget, 3))
    local[rows, axis] = positive - .5
    local[rows[:, None], transverse[axis]] = _sobol()[faces, offset]
    local *= sides[box]
    points = centres[box] + np.einsum("nij,nj->ni", frames[box], local)
    recovered = np.einsum("nji,nj->ni", frames[box], points - centres[box])
    tolerance = 1e-12 * max(1, np.abs(centres).max(), sides.max())
    if (not np.isfinite(points).all() or np.max(np.abs(recovered - local)) > tolerance
            or np.any(np.abs(recovered) > sides[box]/2 + tolerance)):
        raise ValueError("Point missed its face")
    return points, counts


def grid(lo, hi):
    span = np.max(hi - lo)
    if not np.isfinite(span) or span <= 0:
        raise ValueError("Invalid training bounds")
    line = ((np.arange(8) + .5)/8 - .5) * span
    return (np.stack(np.meshgrid(line, line, line, indexing="ij"), axis=-1).reshape(-1,3)
            + (lo + hi)/2)


def descriptor(points, basis):
    return cKDTree(points).query(basis)[0]


def chamfer(a, b):
    """Use prebuilt exact KD trees. Cache unordered pairs, including zero."""
    value = (a.query(b.data)[0].mean() + b.query(a.data)[0].mean()) / 2
    if not np.isfinite(value) or value < 0:
        raise ValueError("Invalid Chamfer distance")
    return float(value)


def shortlist(features, length=256, block=128):
    # Rows are in ascending stable group ID order. Include one extra for ties.
    if not np.isfinite(features).all() or len(features) < length + 2:
        raise ValueError("Insufficient valid descriptors")
    ids, distances = [], []
    for start in range(0, len(features), block):
        chunk = features[start:start+block]
        d = cdist(chunk, features)
        ix = np.arange(len(chunk))
        d[ix, start+ix] = np.inf
        ranked = np.argsort(d, axis=1, kind="stable")[:, :length+1]
        ids.append(ranked)
        distances.append(np.take_along_axis(d, ranked, axis=1))
    return np.vstack(ids), np.vstack(distances)
