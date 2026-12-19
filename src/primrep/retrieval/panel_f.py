"""Batch F lock. Keep the original calibration queries and retire the spent panel."""

import argparse
from pathlib import Path

from primrep.batch_d import read_checked, save
from primrep.data.assembly import digest
from primrep.retrieval.pool import checked
from primrep.retrieval.prepare import read_features

SEED = "3dprimrep-wp03-confirmation-v2"
PREVIOUS = "f47bdc1558050499f02b842c8571cfc900cc238b3cd40d25fe4be3b40a9d5d33"
PREPARED = "f8e4cbc2ba8af9608b52e048c6f8b9f2995bd5f49e8c175ee858eebf92cf62ee"
OLD_STABILITY = "ac04357218c90da560ff0b6da7d26cb810f365ab759a5da25d07264d84cefd0f"
LADDER = (256, 384, 512)


def fresh(previous):
    excluded = set(previous["calibration"] + previous["confirmation"])
    if len(excluded) != 128 or not set(previous["stability"]) <= set(previous["calibration"]):
        raise ValueError("Invalid parent panel")
    strata = [[], [], [], []]
    for group, count in previous["counts"].items():
        if group not in excluded:
            strata[(count > 6) + (count > 10) + (count > 16)].append(group)
    if min(map(len, strata)) < 16:
        raise ValueError("Insufficient fresh groups")
    return [g for ids in strata for g in sorted(ids, key=lambda g: digest([SEED, g]))[:16]]


def protocol(previous):
    return dict(experiment="E-WP03-003", parent=PREVIOUS, prepared=PREPARED,
                dataset=previous["dataset"], split=previous["split"], seed=SEED,
                calibration=previous["calibration"], stability=previous["stability"],
                confirmation=fresh(previous), ladder=list(LADDER), resolution=1024,
                diagnostic=2048, min_hits=144, min_local=46, max_relative=.10)


def inputs(root, old, out, checksum):
    plan = read_checked(out/"panel.json", checksum)
    parent, allowed = checked(root, old, PREVIOUS)
    if plan != protocol(parent):
        raise ValueError("Wrong experiment panel")
    header = read_features(old, PREVIOUS, PREPARED)
    return dict(parent, confirmation=plan["confirmation"]), allowed, header


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("old", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    parent, _ = checked(args.root, args.old, PREVIOUS)
    lock = protocol(parent)
    args.out.mkdir(parents=True, exist_ok=True)
    if not (args.out/"panel.json").exists() and any(args.out.iterdir()):
        raise ValueError("Expected a fresh destination")
    print(save(args.out/"panel.json", lock))
