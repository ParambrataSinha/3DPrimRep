"""E-WP03-004. Exhaustive search on the frozen 16-query panel only."""

import argparse
from pathlib import Path

import numpy as np

from primrep.batch_d import read_checked, save, sha
from primrep.retrieval import gate, sample_g, stability_f
from primrep.retrieval.pairs import Cache, keys
from primrep.retrieval.verify import restore


def describe(before, after, ranks):
    valid = (before > 0) & (after > 0)
    delta = after - before
    relative = abs(delta[valid]) / before[valid]
    return dict(edges=before.size, hits=int((ranks <= 10).sum()),
                decreases=int((delta < 0).sum()), over_ten_percent=int((relative > 0.1).sum()),
                median_signed=float(np.median(delta)) if delta.size else None,
                relative=stability_f.distribution(relative))


def diagnostics(before, after, ranks, q, neighbours, usage):
    extended = np.asarray(usage) > 0
    affected = extended[q, None] | extended[neighbours]
    summary = {name: describe(before[mask], after[mask], ranks[mask])
               for name, mask in (("extended", affected), ("original_only", ~affected))}
    summary["query"] = [describe(x, y, r) for x, y, r in zip(before, after, ranks, strict=True)]
    return summary


def baseline(parent, previous, q, n):
    audit = read_checked(parent / "stability/audit.json", previous["audit"])
    candidates = np.array([[j for j in range(n) if j != i] for i in q])
    indices = keys(q[:, None], candidates, n)
    saved = restore(parent / "stability", previous["pairs"], set(indices.ravel()), 2048)
    low = np.array([[saved[key] for key in row] for row in indices])
    prior, before, ties = gate.rank(candidates, low)
    if q.tolist() != audit["query"] or prior.tolist() != audit["reference"]:
        raise ValueError("Changed Batch F queries or rankings")
    return prior, before, ties, low, candidates


def run(root, old, parent, out, sampling):
    lock, _, files, previous = sample_g.inputs(root, old, parent)
    report = read_checked(out / "sampling.json", sampling)
    identity = read_checked(out / "identity.json", report["identity"])
    usage = read_checked(out / "usage.json", report["usage"])
    files["points4096.npy"] = sha(out / "points4096.npy")
    ids = list(lock["members"])
    n = len(ids)
    if (identity["parent"] != sample_g.PARENT or identity["sampler"] != sha(Path(sample_g.__file__))
            or report["files"] != files or len(usage) != n):
        raise ValueError("Changed inputs")
    q = np.array([ids.index(group) for group in lock["stability"]])
    prior, before, low_ties, low, candidates = baseline(parent, previous, q, n)
    inputs = dict(experiment="E-WP03-004", sampling=sampling, stage=sha(Path(__file__)),
                  grade=sha(Path(stability_f.__file__)), rank=sha(Path(gate.__file__)))
    cache = Cache(out, inputs, workers=4)
    high, _, ties, cost, others, cd = gate.exhaust(q, n, cache, "stability", 4096)
    if not np.array_equal(candidates, others):
        raise ValueError("Search populations differ")
    # Candidate order is ascending group ID, including for equal distances.
    positions = np.argsort(cd, axis=1, kind="stable").argsort(axis=1) + 1
    columns = prior - (prior > q[:, None])
    if not np.array_equal(np.take_along_axis(others, columns, axis=1), prior):
        raise ValueError("Reference edges changed")
    after = np.take_along_axis(cd, columns, axis=1)
    ranks = np.take_along_axis(positions, columns, axis=1)
    verdict = stability_f.grade(before, after, ranks)
    transitions = [[int(q[i]), int(others[i, j])]
                   for i, j in np.argwhere((low == 0) != (cd == 0))]
    if transitions:
        verdict["gates"]["zero_review"] = False
        verdict["passed"] = False
    audit = dict(query=q.tolist(), original=prior.tolist(), reference=high.tolist(),
                 before=before.tolist(), after=after.tolist(), new_ranks=ranks.tolist(),
                 zero_transitions=transitions)
    verdict.update(inputs=inputs, pairs=cost, all_zero_transitions=len(transitions),
                   directed_zeros=[int((low == 0).sum()), int((cd == 0).sum())],
                   boundary=[int(low_ties.sum()), int(ties.sum())],
                   diagnostics=diagnostics(before, after, ranks, q, prior, usage),
                   audit=save(out / "stability/audit.json", audit))
    print(save(out / "stability.json", verdict), verdict["gates"], verdict["overall"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "old", "parent", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("sampling")
    run(**vars(parser.parse_args()))
