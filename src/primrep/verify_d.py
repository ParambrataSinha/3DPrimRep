"""Read-only checks over a locked dataset. No real-data near ties or fitted scores."""

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from primrep.batch_d import load_dataset, read_shape
from primrep.data.assembly import digest
from primrep.geometry.boxes import Box
from primrep.orderings import scalar_order


def mask(n, k):
    if not 1 <= n <= k:
        raise ValueError("Invalid number of real leaves")
    return np.arange(k) < n


def verify_order(boxes, permutation):
    if len(permutation) != len(boxes) or set(permutation) != set(boxes):
        raise ValueError("Invalid permutation")
    inverse = {identifier: i for i, identifier in enumerate(permutation)}
    ordered = np.stack([boxes[i].features() for i in permutation])
    if not np.array_equal(ordered[[inverse[i] for i in boxes]],
                          np.stack([box.features() for box in boxes.values()])):
        raise ValueError("Inverse mismatch")


def verify(root, checksum):
    info, rows = load_dataset(root, checksum)
    pool = []
    counts = {r: Counter(shapes_with_ties=0, tied_gaps=0) for r in ("volume","x","y","z")}
    total, gaps = 0, 0
    observed = {c: np.zeros(data["K"], dtype=int) for c, data in info["categories"].items()}
    for key, r in rows.items():
        leaves = read_shape(root, r)["leaves"]
        slots = observed[r["category"]]
        slots += mask(len(leaves), len(slots))
        if r["category"] != "chair" or r["partition"] != "training":
            continue
        if r["upstream"] != "train":
            raise ValueError("Out-of-pool chair")
        pool.append(key)
        total += len(leaves)
        gaps += len(leaves) - 1
        boxes = {}
        for item in leaves:
            b = item["canonical"]
            boxes[int(item["instance"],16)] = Box(b["features"][:3], b["features"][3:6],
                                                    b["rotation"])
        if len(boxes) != len(leaves):
            raise ValueError("Instance collision")
        shuffled = dict(sorted(boxes.items(), key=lambda p: digest(["verify", p[0]])))
        for rule, values in counts.items():
            ordering = scalar_order(boxes, rule)
            if ordering != scalar_order(shuffled, rule):
                raise ValueError("Input enumeration changed scalar order")
            verify_order(boxes, ordering.ids)
            ties = sum(x == y for x,y in zip(ordering.primary, ordering.primary[1:]))
            values["tied_gaps"] += ties
            values["shapes_with_ties"] += int(ties > 0)
        declaration = sorted(leaves, key=lambda leaf: leaf["declaration_index"])
        if [leaf["declaration_index"] for leaf in declaration] != list(range(len(leaves))):
            raise ValueError("Missing declaration")
        verify_order(boxes, [int(leaf["instance"],16) for leaf in declaration])
    for c, slots in observed.items():
        if slots.tolist() != info["categories"][c]["total"]["occupied"]:
            raise ValueError("Occupancy mismatch")
    return dict(dataset=checksum, experiment="E-WP02-002", records_verified=len(rows),
                chair_training=dict(pool=digest(sorted(pool)), shapes=len(pool), leaves=total,
                                    adjacent_gaps=gaps, exact=counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("checksum")
    args = parser.parse_args()
    print(json.dumps(verify(args.dataset, args.checksum), indent=2, sort_keys=True))
