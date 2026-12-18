"""Score a sealed W15 packet. Keep per-case answers and source keys private."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from primrep.batch_d import load_dataset, read_checked, read_shape, save, sha
from primrep.blind import sample, targets


CHAIR_RANKS = "848eadd497355d416113442528bd858cda81058d4160f681c0db0fc48f20a506"


def pair_counts(nodes, labels, ranks, flat, relations):
    counts = Counter(correct=0, violations=0, ambiguous=0, equal=0)
    for i, j in combinations(range(len(nodes)), 2):
        a, b = nodes[i], nodes[j]
        if flat:
            if not a["leaf"] or not b["leaf"]:
                continue
            field = "flat"
        else:
            if a["parent"] != b["parent"]:
                continue
            field = "local"
        x, y = labels[i], labels[j]
        if "ambiguous" in (x, y):
            counts["ambiguous"] += 1
        elif ranks[x] == ranks[y]:
            counts["equal"] += 1
        else:
            if a[field] == b[field]:
                raise ValueError("Repeated declaration index")
            result = "correct" if (ranks[x]-ranks[y])*(a[field]-b[field]) > 0 else "violations"
            counts[result] += 1
            relation = " before ".join(sorted((x,y), key=ranks.get))
            relations[relation][result] += 1
    return dict(counts)


def summarize(cases, labels, ranks, flat=False):
    relations = defaultdict(Counter)
    stats = {key: pair_counts(v["nodes"], labels[key], ranks, flat, relations)
             for key, v in cases.items()}
    valid = [Fraction(r["correct"], r["correct"] + r["violations"])
             for r in stats.values() if r["correct"] + r["violations"]]
    mean = sum(valid) / len(valid) if valid else None
    totals = {k: sum(v[k] for v in stats.values()) for k in next(iter(stats.values()))}
    summary = dict(evaluable=len(valid), mean=float(mean) if valid else None, **totals,
                   with_violations=sum(r["violations"] > 0 for r in stats.values()),
                   relations=dict(relations))
    if not flat:
        summary["eligible"] = len(valid) >= 40 and mean >= Fraction(9, 10)
    return summary, stats


def score(root, checksum, out, label_sha, source):
    sealed = read_checked(out/"labels.json", label_sha)
    packet = read_checked(out/"packet.json", sealed["packet"])
    if packet["dataset"] != checksum or any(sha(out/"blind"/p) != h
                                             for p,h in packet["sheets"].items()):
        raise ValueError("Blind packet mismatch")
    info, rows = load_dataset(root, checksum)
    if info["quarantine"] or info["changed_groups"]:
        raise ValueError("Unresolved geometry or groups")
    private = read_checked(out/"private.json", packet["private"])
    excluded = read_checked(root/"development.json", info["development"])
    keys = sample(rows, excluded)
    labels = sealed["labels"]
    if set(labels) != set(private) or len(private) != 50:
        raise ValueError("Incomplete label set")
    for i, key in enumerate(keys, 1):
        case = f"{i:02}"
        data = private[case]
        nodes = targets(read_shape(root, rows[key]))
        if (data["key"] != key or data["nodes"] != nodes or len(labels[case]) != len(nodes)
                or data["leaves"] != rows[key]["count"]):
            raise ValueError("Wrong case or target count")
    table = source / "stats/part_semantics/PGP-Chair.txt"
    if sha(table) != CHAIR_RANKS:
        raise ValueError("Unknown chair vocabulary")
    ranks = {}
    for line in table.read_text().splitlines():
        rank, name, *_ = line.split()
        ranks[name.split("/")[-1]] = int(rank)
    primary, per_case = summarize(private, labels, ranks)
    proxy, flat_cases = summarize(private, labels, ranks, flat=True)
    details = save(out/"details.json", dict(siblings=per_case, flat=flat_cases))
    depth = Counter(n["depth"] for v in private.values() for n in v["nodes"])
    size = Counter(v["leaves"] for v in private.values())
    observed = [x for row in labels.values() for x in row]
    report = dict(experiment="E-WP02-003", dataset=checksum, packet=sealed["packet"],
                  labels=label_sha, assessor=sealed["assessor"], details=details,
                  rank_table=CHAIR_RANKS, programs=len(keys), targets=len(observed),
                  ambiguous=observed.count("ambiguous"), depth=dict(depth),
                  leaf_counts=dict(size), siblings=primary, flattened=proxy)
    print(save(out/"audit.json", report))
    for name in ("siblings", "flattened"):
        print(name, {k:v for k,v in report[name].items() if k != "relations"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("checksum")
    parser.add_argument("output", type=Path)
    parser.add_argument("sealed")
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    score(args.dataset, args.checksum, args.output, args.sealed, args.source)
