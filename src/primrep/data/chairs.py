"""Batch K clean chair representations and CPU reference loss."""
import numpy as np

from primrep.data.assembly import digest
from primrep.data.scaling import SharedStats
from primrep.orderings import ScalarOrder, scalar_order
from primrep.predictors.distortion import weighted_geometry

RULES = ("height", "volume", "hilbert", "random")
SEED = "3dprimrep-sprint0-random-v1"
CAPACITY = 51


def hilbert(point, bits=10):
    """Skilling axes to transpose, then interleave most significant bits."""
    x = list(map(int, point))
    if len(x) != 3 or bits < 1 or any(v < 0 or v >= 1 << bits for v in x):
        raise ValueError("Outside Hilbert grid")
    for bit in range(bits - 1, 0, -1):
        q = 1 << bit
        for i in range(3):
            if x[i] & q:
                x[0] ^= q - 1
            else:
                exchange = (x[0] ^ x[i]) & (q - 1)
                x[0] ^= exchange
                x[i] ^= exchange
    x[1] ^= x[0]
    x[2] ^= x[1]
    correction = 0
    for bit in range(bits - 1, 0, -1):
        if x[2] & (1 << bit):
            correction ^= (1 << bit) - 1
    return sum((((v ^ correction) >> b) & 1) << (3*b + 2-i)
               for b in range(bits) for i, v in enumerate(x))


def cells(centres, bounds):
    lo, hi = np.asarray(bounds, dtype=float)
    span = max(hi - lo)
    if not span > 0 or not np.isfinite(centres).all():
        raise ValueError("Invalid training cube")
    u = (centres - (lo + hi - span)/2) / span
    return np.clip(np.floor(1024*u), 0, 1023).astype(int)


def orders(boxes, group, bounds):
    keys = {i: (*box.features(), i) for i, box in boxes.items()}
    ids = sorted(keys, key=keys.get)
    grid = cells(np.array([boxes[i].center for i in ids]), bounds)
    h = {i: hilbert(p) for i, p in zip(ids, grid)}
    y = {i: keys[i][1] for i in ids}

    def order(primary, name):
        seq = tuple(sorted(ids, key=primary.get))  # stable geometry fallback
        return ScalarOrder(seq, tuple(primary[i] for i in seq), name)

    priority = {i: (digest([SEED, group, j]), j) for j, i in enumerate(ids)}
    return ids, dict(height=order(y, "y"), volume=scalar_order(boxes, "volume"),
                     hilbert=order(h, "hilbert"), random=order(priority, "random"))


def fit(rows):
    stats = SharedStats.fit(rows)
    floor = 1e-6 * np.maximum(1, np.max(abs(rows), axis=0))
    constant = np.all(rows == rows[0], axis=0)
    hits = np.flatnonzero(~constant & (stats.scale <= floor))
    if len(hits):
        raise ValueError(f"Review scale floor on channels {hits}: {stats.scale[hits]} <= {floor[hits]}")
    return stats, dict(mean=stats.mean.tolist(), scale=stats.scale.tolist(),
                       floor=floor.tolist(), constant=constant.tolist())


def pack(stats, rows):
    if not 1 <= len(rows) <= CAPACITY:
        raise ValueError("Invalid leaf count")
    x = np.zeros((CAPACITY, 13))
    x[:len(rows), :12] = weighted_geometry(stats, rows)
    x[:len(rows), 12] = 1
    if not np.isfinite(x.astype(np.float32)).all():
        raise ValueError("Invalid model tensor")
    return x


def reference_loss(error, mask, padded=False):
    """Per-shape velocity loss. Mask is clean target metadata."""
    if error.shape[-2:] != (51, 13) or mask.shape != error.shape[:-1] or mask.dtype != bool:
        raise ValueError("Expected clean boolean mask and 51x13 errors")
    sq = np.square(error.astype(float))
    valid = np.ones_like(mask) if padded else mask
    geom = np.where(valid[..., None], sq[..., :12], 0).sum(axis=(-2, -1))
    return geom / (12 * np.maximum(1, valid.sum(-1))) + sq[..., 12].mean(-1)


def presence(x):
    if x.shape[-2:] != (51, 13):
        raise ValueError("Expected 51x13 outputs")
    keep = x[..., 12] >= .5
    occupied_suffix = np.logical_or.accumulate(keep[..., ::-1], axis=-1)[..., ::-1]
    return keep, dict(holes=(~keep & occupied_suffix).sum(-1), empty=~keep.any(-1),
                      nonfinite=(~np.isfinite(x)).sum(axis=(-2, -1)))
