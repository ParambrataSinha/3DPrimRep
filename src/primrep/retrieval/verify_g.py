"""Read-only self-check for E-WP03-004. No use of scoring or retrieval routines."""

import argparse
from pathlib import Path
from statistics import median

import numpy as np
from scipy.spatial.distance import cdist

from primrep.batch_d import read_checked, sha
from primrep.retrieval import sample_g
from primrep.retrieval.verify import require, restore


def dense(source, target):
    # Bound temporary memory while computing both directions exactly.
    minima = np.full(len(target), np.inf)
    source_sum = 0.0
    for start in range(0, len(source), 256):
        distances = cdist(source[start:start + 256], target)
        source_sum += distances.min(axis=1).sum()
        np.minimum(minima, distances.min(axis=0), out=minima)
    return 0.5 * (source_sum / len(source) + minima.mean())


def verify(root, old, parent, out, sampling, verdict):
    lock, _, _, previous = sample_g.inputs(root, old, parent)
    sample = read_checked(out / "sampling.json", sampling)
    read_checked(out / "identity.json", sample["identity"])
    require(sha(out / "points4096.npy") == sample["files"]["points4096.npy"], "Cloud changed")
    usage = read_checked(out / "usage.json", sample["usage"])
    result = read_checked(out / "stability.json", verdict)
    require(result["inputs"]["sampling"] == sampling, "Sampling digest")
    audit = read_checked(out / "stability/audit.json", result["audit"])
    prior = read_checked(parent / "stability/audit.json", previous["audit"])
    groups = sorted(lock["members"])
    n = len(groups)
    queries = [groups.index(g) for g in lock["stability"]]
    require(queries == audit["query"] == prior["query"], "Diagnostic panel")
    require(len(queries) == 16 and set(lock["stability"]).isdisjoint(lock["confirmation"]),
            "Panel separation")

    def key(i, j):
        return min(i, j) * n + max(i, j)

    needed = {key(i, j) for i in queries for j in range(n) if i != j}
    low = restore(parent / "stability", previous["pairs"], needed, 2048)
    high = restore(out / "stability", result["pairs"], needed, 4096)
    clouds = [np.load(p, mmap_mode="r", allow_pickle=False)
              for p in (parent / "points2048.npy", out / "points4096.npy")]
    hits = local = extended = changed_zero = 0
    changes = []
    for row, i in enumerate(queries):
        others = [j for j in range(n) if j != i]
        before = sorted(others, key=lambda j: low[key(i, j)])[:10]
        after = sorted(others, key=lambda j: high[key(i, j)])
        require(before == prior["reference"][row] == audit["original"][row]
                and after[:10] == audit["reference"][row], "Reference mismatch")
        changed_zero += sum((low[key(i, j)] == 0) != (high[key(i, j)] == 0) for j in others)
        hits += len(set(before) & set(after[:10]))
        local += len(set(before[:3]) & set(after[:10]))
        for col, j in enumerate(before):
            a, b = low[key(i, j)], high[key(i, j)]
            require(a == audit["before"][row][col] and b == audit["after"][row][col]
                    and after.index(j) + 1 == audit["new_ranks"][row][col], "Paired edge")
            extended += bool(usage[i] or usage[j])
            if a > 0 and b > 0:
                changes.append(abs(a - b) / a)
            for points, value in zip(clouds, (a, b), strict=True):
                require(abs(dense(points[i], points[j]) - value) <= 1e-12, "Dense distance")
    require(extended == result["diagnostics"]["extended"]["edges"], "Extension use")
    require(changed_zero == result["all_zero_transitions"], "Zero transitions")
    change = median(changes) if changes else None
    gates = dict(S1=hits >= 144, S2=local >= 46, S3=change is not None and change <= .10,
                 zero_review=changed_zero == 0)
    require(gates == result["gates"] and all(gates.values()) == result["passed"], "Verdict")
    stats = result["overall"]
    require(hits == stats["hits"] and local == stats["local"], "Neighbour counts")
    if changes:
        require(stats["relative"]["median"] == change, "Median mismatch")
    for directory in (out, parent):
        for name in ("shortlist.npy", "features.npy", "calibration", "confirmation",
                     "production", "graph.npz"):
            require(not (directory / name).exists(), "Unexpected downstream output")
    print("Retained", hits, local, "Median", change, "Extended", extended, gates)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "old", "parent", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("sampling")
    parser.add_argument("verdict")
    verify(**vars(parser.parse_args()))
