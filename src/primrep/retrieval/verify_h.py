"""Check saved Batch H evidence without launching a search."""
import argparse
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from primrep.batch_d import read_checked, sha
from primrep.retrieval import batch_h as h
from primrep.retrieval.verify import require


def verify(root, old, parent, prior, out):
    require((out / "identity.json").is_file(), "Missing evidence")
    token, targets, paths, q, _, pairs, _, pp, _ = h.load(root, old, parent, prior, out)
    n = len(targets)
    samples = h.clouds(paths)
    matched = read_checked(out / "h2.json", "279ce96d2fb2bae695f45181f1fa2067d2e2660c972bd00641bf92b94af5044f")
    rows = read_checked(out / "matched.json", matched["evidence"])
    result = read_checked(out / "h3.json", "0de23f37d1a5254f372b7e75b06af8f7541b2c78de63bde8fb7852418c2191f8")
    require(result["identity"] == matched["identity"] == token, "Stage identity")
    audit = read_checked(out / "audit.json", result["evidence"])
    require(audit["query"] == q.tolist(), "Panel")
    chunks = sorted((out / "ps").glob("*.bin"), key=lambda p: int(p.name.split("-")[0]))
    values = []
    for path in chunks:
        start, digest = path.stem.split("-")
        require(int(start) == len(values) and sha(path) == digest, "Chunk mismatch")
        values.extend(np.fromfile(path, dtype="<f8").reshape(-1, 2))
    saved = dict(zip(pairs, values, strict=True))
    require(h.integrity(targets, pairs, pp, np.array(values)) == result["checks"], "Bounds")
    def key(i, j):
        return min(i, j)*n + max(i, j)
    h.verify_edges(targets, samples, rows["keys"], rows["ps"])
    times = []
    for start in range(0, 160, 40):
        then = perf_counter()
        for k in rows["keys"][start:start+40]:
            require(np.array_equal(h.evaluate(targets, samples, k), saved[k]), "Serial replay")
        times.append(perf_counter() - then)
    hits = local = 0
    changes = []
    for r, i in enumerate(q.tolist()):
        candidates = [j for j in range(n) if j != i]
        a, b = [sorted(candidates, key=lambda j: saved[key(i,j)][k]) for k in (0,1)]
        require(a[:10] == audit["original"][r] and b[:10] == audit["reference"][r], "Ranking")
        hits += len(set(a[:10]) & set(b[:10]))
        local += len(set(a[:3]) & set(b[:10]))
        for c,j in enumerate(a[:10]):
            x,y = saved[key(i,j)]
            require(audit["before"][r][c] == x and audit["after"][r][c] == y
                    and audit["ranks"][r][c] == b.index(j)+1, "Pair mismatch")
            changes.append(abs(x-y)/x)
    h.verify_edges(targets, samples, [key(i,j) for i,row in zip(q,audit["original"]) for j in row],
                   np.stack([audit["before"],audit["after"]],-1).reshape(-1,2))
    stats = result["overall"]
    require((hits,local,median(changes)) == (stats["hits"],stats["local"],stats["relative"]["median"])
            and result["passed"] == (hits >= 144 and local >= 46 and median(changes) <= .10),
            "Gate recount")
    for directory in (parent, prior, out):
        for name in ("features.npy","shortlist.npy","confirmation","calibration","production","graph.npz"):
            require(not (directory/name).exists(), "Unexpected downstream stage")
    print(hits, local, median(changes), "H2 serial seconds by query stratum", times)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root","old","parent","prior","out"):
        parser.add_argument(name,type=Path)
    verify(**vars(parser.parse_args()))
