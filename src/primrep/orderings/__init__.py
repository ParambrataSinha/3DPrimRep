"""Deterministic permutations of already canonical, unpadded boxes."""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from primrep.geometry.boxes import Box


_AXES = {"x": (0, 1, 2), "y": (1, 2, 0), "z": (2, 0, 1)}


@dataclass(frozen=True)
class ScalarOrder:
    ids: tuple[int, ...]
    primary: tuple[float, ...]
    rule: str

    def features(self, boxes: Mapping[int, Box]) -> np.ndarray:
        return np.stack([boxes[i].features() for i in self.ids])


def scalar_order(boxes: Mapping[int, Box], rule: str) -> ScalarOrder:
    """Use stable instance IDs only after all geometric fields agree."""
    if rule != "volume" and rule not in _AXES:
        raise ValueError(f"Unsupported scalar rule: {rule}")
    if not boxes or any(not isinstance(i, int) for i in boxes):
        raise ValueError("Supply real boxes indexed by non-semantic integer IDs")

    def key(i):
        box = boxes[i]
        if rule == "volume":
            volume = float(np.prod(box.lengths))
            if not np.isfinite(volume) or volume <= 0:
                raise ValueError("Volume outside positive float64 range")
            prefix = (-volume, *box.center)
        else:
            prefix = tuple(box.center[j] for j in _AXES[rule])
        return (*prefix, *box.features()[3:], i)

    keys = sorted(key(i) for i in boxes)
    sign = -1 if rule == "volume" else 1
    return ScalarOrder(
        tuple(k[-1] for k in keys), tuple(float(sign * k[0]) for k in keys), rule
    )
