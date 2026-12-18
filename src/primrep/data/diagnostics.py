"""Raw frame measurements only. Candidate rotations never replace observations."""

from itertools import product

import numpy as np

from primrep.data.assembly import digest


SIGNS = np.array(list(product((-1, 1), repeat=3)), dtype=float)


def diagnose(raw):
    center, sides, frame = (np.asarray(raw[k], dtype=np.float64)
                            for k in ("center", "lengths", "frame"))
    if not all(np.isfinite(a).all() for a in (center, sides, frame)):
        return {"status": "nonfinite"}
    if np.any(sides <= 0):
        return {"status": "nonpositive"}
    det = float(np.linalg.det(frame))
    metrics = dict(determinant=det, det_error=abs(det - 1),
                   orth=float(np.linalg.norm(frame.T @ frame - np.eye(3))),
                   axis=float(np.max(np.abs(np.linalg.norm(frame, axis=0) - 1))))
    if det == 0:
        return dict(metrics, status="singular")
    # For a negative determinant, first test a local z sign relabelling.
    candidate = frame.copy()
    if det < 0:
        candidate[:, 2] *= -1
    u, _, vt = np.linalg.svd(candidate)
    rotation = u @ vt
    delta = rotation - candidate
    moves = (SIGNS * (sides / 2)) @ delta.T
    metrics.update(status="negative" if det < 0 else "measured",
                   frame_change=float(np.linalg.norm(delta)),
                   corner_change=float(np.linalg.norm(moves, axis=1).max() / sides.max()))
    return metrics


def raw_key(raw):
    """Exact multiset identity under signed axis permutations, without projection."""
    def clean(v):
        return float(v) if v else 0.0

    axes = []
    for length, axis in zip(raw["lengths"], zip(*raw["frame"]), strict=True):
        vector = tuple(clean(v) for v in axis)
        axes.append((length, min(vector, tuple(clean(-v) for v in vector))))
    return tuple(clean(v) for v in raw["center"]), tuple(sorted(axes))


def inspect_leaves(rows):
    flags = set()
    for row in rows:
        raw = row["raw"]
        row["diagnostics"] = diagnose(raw)
        status = row["diagnostics"]["status"]
        flags.add(status)
        if status == "nonfinite":
            # Strict JSON, retaining the sign/type of the invalid values.
            for key in ("center", "lengths", "frame"):
                values = np.array(raw[key], dtype=float)
                raw[key] = np.where(np.isfinite(values), values.astype(object),
                                    values.astype(str).astype(object)).tolist()
    if flags - {"measured", "negative"}:
        return "invalid", None
    identity = digest(sorted(raw_key(r["raw"]) for r in rows))
    return ("negative" if "negative" in flags else "measured"), identity
