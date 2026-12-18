"""D002-D. Preserve raw geometry and use one SVD basis per signed-axis orbit."""

import numpy as np

from primrep.data.diagnostics import SIGNS
from primrep.geometry.boxes import Box, PROPER_RELABELINGS, canonicalize, corner_error


LIMITS = dict(orth=1e-6, det_error=1e-6, axis=1e-6, frame_change=5e-7, corner_change=5e-7)
GROUP = np.stack(PROPER_RELABELINGS)
# Right multiplication by any group member only permutes this complete orbit.
PRODUCT = np.array([[next(i for i, q in enumerate(GROUP) if np.array_equal(a @ b, q))
                     for b in GROUP] for a in GROUP])
if not np.all(np.sort(PRODUCT, axis=1) == np.arange(24)):
    raise RuntimeError("Incomplete relabelling group")


class Review(ValueError):
    """A raw shape needs researcher review, never drop a leaf."""


def check_limits(measured):
    for name, limit in LIMITS.items():
        if not 0 <= measured[name] <= limit:
            raise Review(f"{name} outside limit: {measured[name]}")


def orbit_choice(frame):
    # Same trace/row-major tie rule as Batch A, including at exact symmetry.
    orbit = frame @ GROUP
    scores = np.trace(orbit, axis1=1, axis2=2)
    best = np.flatnonzero(scores == scores.max())
    return min(best, key=lambda i: tuple(orbit[i].flat))


def correct(raw):
    c, sides, r = (np.asarray(raw[k], dtype=np.float64) for k in ("center", "lengths", "frame"))
    if (c.shape != (3,) or sides.shape != (3,) or r.shape != (3, 3)
            or not all(np.isfinite(v).all() for v in (c, sides, r)) or np.any(sides <= 0)):
        raise Review("Invalid raw geometry")
    det = float(np.linalg.det(r))
    if det <= 0:
        raise Review("Negative or singular frame")
    gram = r.T @ r - np.eye(3)
    orth = float(np.linalg.norm(gram))
    exact = orth == 0 and det == 1
    accepted = r
    if not exact:
        # Pick the same basis for equivalent inputs, then undo it before D002
        # measurements. This avoids order-dependent SVD roundoff in exact hashes.
        basis = GROUP[orbit_choice(r)]
        u, _, vt = np.linalg.svd(r @ basis)
        accepted = (u @ vt) @ basis.T
    delta = accepted - r
    moves = (SIGNS * (sides / 2)) @ delta.T
    measurements = dict(orth=orth, det_error=abs(det - 1),
                        axis=float(np.max(np.abs(np.linalg.norm(r, axis=0) - 1))),
                        frame_change=float(np.linalg.norm(delta)),
                        corner_change=float(np.linalg.norm(moves, axis=1).max() / sides.max()))
    check_limits(measurements)
    return Box(c, sides, accepted), measurements, not exact


def encode(raw):
    accepted, errors, projected = correct(raw)
    box, q = canonicalize(accepted)
    # Each row of PRODUCT enumerates every candidate for a different input
    # labelling. Check all 24 winners via their exact common candidate keys.
    orbit = accepted.frame @ GROUP
    traces = np.trace(orbit, axis1=1, axis2=2)
    ranks = -traces
    if (traces == traces.max()).sum() > 1:
        order = sorted(range(24), key=lambda i: (-traces[i], *orbit[i].flat))
        ranks = np.argsort(order)
    wins = PRODUCT[np.arange(24), np.argmin(ranks[PRODUCT], axis=1)]
    if not np.all(GROUP[wins] == q) or not np.array_equal(GROUP[orbit_choice(box.frame)], np.eye(3)):
        raise RuntimeError("Inconsistent canonical representative")
    # Verify paired length permutations independently for all starting labels.
    local = np.abs(GROUP).transpose(0, 2, 1) @ accepted.lengths
    follow = GROUP.transpose(0, 2, 1) @ q
    if not np.all(np.einsum("nji,nj->ni", np.abs(follow), local) == box.lengths):
        raise RuntimeError("Relabelling changed lengths")
    features = box.features()
    features[features == 0] = 0.0
    a, b = features[6:9], features[9:]
    decoded = Box(features[:3], features[3:6], np.column_stack((a, b, np.cross(a, b))))
    errors["reconstruction"] = float(corner_error(accepted, decoded) / box.lengths.max())
    if not errors["reconstruction"] <= 1e-9:
        raise RuntimeError("Two-column reconstruction failed")
    return dict(features=features.tolist(), rotation=box.frame.tolist(),
                relabelling=q.astype(int).tolist(), projected=projected, errors=errors)
