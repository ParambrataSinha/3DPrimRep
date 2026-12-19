"""Independent audit of private D009-C draws against the direct D009-B estimator."""
import argparse
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np

from primrep.batch_d import read_checked, sha
from primrep.batch_l import QUERIES, RULES, TIMES, split
from primrep.predictors.empirical import posterior
from primrep.retrieval.pool import checked
from primrep.retrieval.verify import require


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-10, rtol=1e-10, equal_nan=False)


def recount(iv, bootstrap, summary):
    q, m = iv.shape
    means = iv.sum(axis=1)/m
    se = np.linalg.norm(iv-means[:, None])/(q*np.sqrt(m*(m-1)))
    samples = np.sort(means[bootstrap].sum(axis=1)/q)
    ci = np.interp([.025, .975], np.linspace(0, 1, len(samples)), samples)
    close([means.mean(), se, *ci], [summary["mean"], summary["mc_se"], *summary["query_ci95"]])


def verify(root, out, expected):
    report = read_checked(out/"report.json", expected)
    for file, checksum in report["private_sha256"].items():
        require(sha(out/file) == checksum, "Corrupt private evidence")
    saved = read_checked(out/"split.json", report["config"]["split_sha256"])
    lock, _ = checked(root/"wp02/canonical-v1", root/"wp03/chairs-full-v1", QUERIES)
    require((saved["refs"], saved["queries"]) == split(lock["counts"]), "Split changed")

    def load(name):
        return np.load(out/(name+".npy"), allow_pickle=False)

    counts = load("counts")
    np.testing.assert_array_equal(counts, [lock["counts"][g] for g in saved["refs"]+saved["queries"]])
    rc, qc = counts[:-128], counts[-128:]
    available = np.array([[sum(rc < n), sum(rc == n), sum(rc > n)] for n in qc])
    np.testing.assert_array_equal(available, load("available"))
    bootstrap, noise = load("bootstrap"), load("noise")
    require(sha256(noise.astype("<f8").tobytes()).hexdigest() == report["config"]["noise_sha256"],
            "Noise checksum")
    strata = np.digitize(qc, [7, 11, 17])
    np.testing.assert_array_equal(strata[bootstrap], np.tile(np.sort(strata), (1000,1)))
    values = {}
    for rule in RULES:
        z = load(rule+"-ref-query")
        refs, query = z[:-128], z[-128:]
        np.testing.assert_array_equal(z[:, 12::13], np.arange(51) < counts[:, None])
        perms = np.split(load(rule+"-permutation"), np.cumsum(counts)[:-1])[-128:]
        data = load(rule+"-observations")
        values[rule] = data[..., 0]
        close(data[..., 3:].sum(-1), 1)
        for i, t in enumerate(TIMES):
            record = report["empirical"][rule][i]
            recount(values[rule][i], bootstrap, record["iv"])
            for j in range(4):
                mask = strata == j
                ess, peak = data[i, mask, :, 1], data[i, mask, :, 2]
                sub = record["strata"][j]
                close(np.mean((ess < 2) | (peak >= .99)), sub["union_rate"])
                close(np.mean(data[i, mask, :, 3:], axis=(0, 1)), sub["mass"])
                # First query per count stratum, one different draw at each time.
                q = np.flatnonzero(mask)[0]
                idx = np.r_[perms[q], np.arange(qc[q], 51)]
                y = t*query[q] + (1-t)*noise[q, i, idx].ravel()
                direct = posterior(refs, y, t)
                w = direct.weights
                close(data[i, q, i], [direct.iv, direct.effective_size, w.max(),
                                      w[rc < qc[q]].sum(), w[rc == qc[q]].sum(),
                                      w[rc > qc[q]].sum()])
            ess, peak = data[i, ..., 1], data[i, ..., 2]
            summary = record["support"]
            close([np.median(ess), np.mean((ess < 2) | (peak >= .99))],
                  [summary["ess_median"], summary["union_rate"]])
        print(rule, "verified", values[rule].size, "observations and 20 direct checks")
    for a, b in combinations(RULES, 2):
        for i, diff in enumerate(values[a]-values[b]):
            recount(diff, bootstrap, report["differences"][a+"-"+b][i])
    print("All paired contrasts verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("expected")
    parser.add_argument("--root", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    verify(args.root, args.output, args.expected)
