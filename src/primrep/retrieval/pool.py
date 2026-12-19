"""Freeze a WP03 training allowlist before any geometric retrieval."""

import argparse
from collections import defaultdict
from pathlib import Path

from primrep.batch_d import load_dataset, save, read_checked
from primrep.data.assembly import digest


DATASET = "274a5716916ead649adc2fee021f9af77cc6603394af165becc96c8570c463b8"
SEED = "3dprimrep-wp03-retrieval-v1"


def group_members(rows):
    groups = defaultdict(list)
    forbidden = set()
    for key, r in rows.items():
        if r["partition"] != "training" or r["category"] != "chair":
            forbidden.add(r["group"])
            continue
        if (r["upstream"] != "train" or key != "chair/" + r["shape"]
                or not r["shape"].isdecimal() or not 3 <= r["count"] <= 51):
            raise ValueError("Invalid training membership")
        groups[r["group"]].append(key)
    if forbidden.intersection(groups):
        raise ValueError("Duplicate leakage")
    for group, members in groups.items():
        members.sort()
        if len({(rows[k]["count"], rows[k]["geometry_key"]) for k in members}) != 1:
            raise ValueError("Group geometry mismatch")
    return dict(sorted(groups.items()))


def panel(counts):
    strata = [[], [], [], []]
    for g, n in counts.items():
        strata[(n > 6) + (n > 10) + (n > 16)].append(g)
    for ids in strata:
        ids.sort(key=lambda g: digest([SEED, g]))
        if len(ids) < 32:
            raise ValueError("Insufficient groups")
    return dict(strata=[len(ids) for ids in strata],
                calibration=[g for ids in strata for g in ids[:16]],
                confirmation=[g for ids in strata for g in ids[16:32]],
                stability=[g for ids in strata for g in ids[:4]])


def inventory(root):
    info, rows = load_dataset(root, DATASET)
    groups = group_members(rows)
    counts = {g: rows[v[0]]["count"] for g, v in groups.items()}
    if len(groups) != 2950 or sum(map(len, groups.values())) != 3038:
        raise ValueError("Wrong pool")
    lock = dict(dataset=DATASET, split=info["partitions"], seed=SEED,
                members=groups, counts=counts, **panel(counts))
    return lock, {k:rows[k] for keys in groups.values() for k in keys}


def checked(root, out, expected):
    lock = read_checked(out/"queries.json", expected)
    reference, allowed = inventory(root)
    if lock != reference:
        raise ValueError("Incompatible query or training pool")
    return lock, allowed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest, _ = inventory(args.dataset)
    args.output.mkdir(parents=True, exist_ok=True)
    print(save(args.output/"queries.json", manifest), manifest["strata"])
