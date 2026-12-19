"""Independent numerical recount from native features, saved permutations and PS."""
import argparse
from pathlib import Path

import numpy as np

from primrep.batch_d import read_checked, read_shape, sha
from primrep.batch_k import QUERIES, graph
from primrep.retrieval.pool import checked
from primrep.retrieval.verify import require


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-10, rtol=1e-10, equal_nan=False)


def recount(root, out, expected):
    report = read_checked(out/"report.json", expected)
    for file, checksum in report["private_sha256"].items():
        require(sha(out/file) == checksum, "Changed evidence")
    dataset = root/"wp02/canonical-v1"
    lock, allowed = checked(dataset, root/"wp03/chairs-full-v1", QUERIES)
    ids, ps = graph(root/"wp03/retrieval-v2", lock)
    native = []
    for group in sorted(lock["members"]):
        row = allowed[lock["members"][group][0]]
        leaves = read_shape(dataset, row)["leaves"]
        native.append(np.array(sorted(l["canonical"]["features"] for l in leaves)))
    all_rows = np.concatenate(native)
    mean, std = all_rows.mean(0), all_rows.std(0)
    require((std > 0).all(), "Unexpected constant in locked data")
    close(mean, report["config"]["transform"]["mean"])
    close(std, report["config"]["transform"]["scale"])
    counts = np.array(list(map(len, native)))
    gap = abs(counts[:, None] - counts[ids])
    for rule, scores in report["scores"].items():
        def load(name):
            return np.load(out/f"{rule}-{name}.npy", allow_pickle=False)

        perm = np.split(load("permutation"), np.cumsum(counts)[:-1])
        x = np.zeros((len(native), 51, 13))
        for i, (rows, p) in enumerate(zip(native, perm)):
            require(sorted(p) == list(range(len(rows))), "Invalid saved permutation")
            x[i, :len(p), :12] = ((rows[p]-mean)/std) * np.sqrt([1/3]*6 + [1/6]*6)
            x[i, :len(p), 12] = 1
        packed = load("clean")
        require(packed.dtype == np.float32, "Clean dtype")
        np.testing.assert_array_equal(packed, x.astype(np.float32))
        primary, padded = np.empty_like(ps), np.empty_like(ps)
        blocks = load("squared")
        for i, targets in enumerate(ids):
            diff = x[i] - x[targets]
            padded[i] = np.linalg.norm(diff.reshape(10, -1), axis=1) / ps[i]
            common = np.minimum(counts[i], counts[targets])
            diff[np.arange(51) >= common[:, None]] = 0
            primary[i] = np.sqrt((diff**2).sum((1, 2)) + gap[i]) / ps[i]
            for b, sl in enumerate((slice(3), slice(3,6), slice(6,12))):
                close((diff[..., sl]**2).sum((1, 2)), blocks[i, :, b])
        close(gap, blocks[..., 3])
        close(primary, load("primary"))
        close(padded, load("padded"))
        p1 = scores["p1"]
        for data, summary in [(primary, p1["all"]["ratio"]), (padded, p1["padded"])]:
            close(np.quantile(data, [.5,.95]), [summary["median"], summary["p95"]])
        for name, s in p1["strata"].items():
            mask = ((gap >= 4) & (gap <= 6) if name == "4-6" else
                    gap >= 7 if name == "7+" else gap == int(name))
            require(s["edges"] == mask.sum() and s["queries"] == mask.any(1).sum(), "Support")
            close(np.quantile(primary[mask], [.5,.95]), [s["ratio"]["median"], s["ratio"]["p95"]])
        slots = [x[counts > j, j, :12] for j in range(51)]
        require(list(map(len, slots)) == scores["p3"]["counts"], "Slot support")
        pool = np.vstack(slots)
        total = len(pool)*pool.var(0)
        within = sum(len(v)*v.var(0) for v in slots if len(v))
        for key, sl in zip(("overall","center","lengths","rotation"),
                           (slice(None),slice(3),slice(3,6),slice(6,12))):
            s = scores["p3"][key]
            close([within[sl].sum(), total[sl].sum(), 1-within[sl].sum()/total[sl].sum()],
                  [s["within"], s["total"], s["score"]])
        print(rule, "verified", ids.size, "edges,", len(pool), "valid slots")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("expected")
    parser.add_argument("--root", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    recount(args.root, args.output, args.expected)
