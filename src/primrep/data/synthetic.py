"""Labelled two-leg toy. IDs are test oracles, never sorting keys or model inputs."""

import numpy as np

from primrep.geometry.boxes import Box


def chair(delta: float) -> dict[str, Box]:
    """Keep the centres and seat fixed while varying leg volumes by ±delta."""
    volume = 1 / 16
    if not np.isfinite(delta) or abs(delta) >= volume:
        raise ValueError("Both leg volumes must be positive")
    # Unit height, depth 1/4, width 4*(V ± delta). Both legs touch the seat.
    return {
        "seat": Box([0, 1.0625, 0], [2, 0.125, 1], np.eye(3)),
        "left": Box([-0.5, 0.5, 0], [4 * (volume + delta), 1, 0.25], np.eye(3)),
        "right": Box([0.5, 0.5, 0], [4 * (volume - delta), 1, 0.25], np.eye(3)),
    }
