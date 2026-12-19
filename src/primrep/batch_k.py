"""E-WP03-002 K. Run from the repository root with private WP02 and WP03 inputs."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from primrep.batch_d import read_checked, read_shape, save, sha
from primrep.data.assembly import digest
from primrep.data.chairs import RULES, SEED, fit, orders, pack
from primrep.predictors.chairs import p1, p3, ranks
from primrep.predictors.distortion import synthetic_ties
from primrep.retrieval.pool import checked
from primrep.retrieval.prepare import canonical, store_array
from primrep.retrieval.verify import require

QUERIES = "f47bdc1558050499f02b842c8571cfc900cc238b3cd40d25fe4be3b40a9d5d33"
HEADER = "f8e4cbc2ba8af9608b52e048c6f8b9f2995bd5f49e8c175ee858eebf92cf62ee"
GRAPH = "c50b930180aa488944d1de980220f363148f5a474a362bc81368a9e6b7eb4561"
MAPPING = "975455e1e5df6f7b656bcdbff27b6ba478cbe26c5026dbebd296863e32a6615d"


def graph(root, lock):
    require(sha(root/"graph.npz") == GRAPH, "Graph hash")
    require(read_checked(root/"members.json", MAPPING) == lock["members"], "Mapping")
    with np.load(root/"graph.npz", allow_pickle=False) as g:
        ids, ps = g["neighbours"], g["ps"]
        counts = np.array([lock["counts"][k] for k in sorted(lock["members"])])
        require(g["groups"].tolist() == sorted(lock["members"]) and
                str(g["split"]) == lock["split"] and str(g["mapping"]) == MAPPING and
                np.array_equal(counts, g["counts"]) and
                np.array_equal(counts[ids], g["neighbour_counts"]), "Training alignment")
        require(ids.shape == ps.shape == (2950, 10) and (ids >= 0).all() and
                (np.diff(np.sort(ids), axis=1) > 0).all() and
                (ids != np.arange(len(ids))[:, None]).all() and
                (counts[:, None] == counts[ids]).sum() == 8450, "Graph support")
    return ids, ps


def prepare(dataset, lock, allowed, bounds):
    raw, scales = [], []
    permutations = {r: [] for r in RULES}
    events = {r: [] for r in RULES[:-1]}
    for group in sorted(lock["members"]):
        key = lock["members"][group][0]
        boxes = canonical(read_shape(dataset, allowed[key]))
        ids, views = orders(boxes, group, bounds)
        raw.append(np.stack([boxes[i].features() for i in ids]))
        scales.append(max(1., *(max(abs(b.corners()).max(), b.lengths.max())
                                for b in boxes.values())))
        for rule, order in views.items():
            perm = [ids.index(i) for i in order.ids]
            require(sorted(perm) == list(range(len(ids))), "Invalid permutation")
            permutations[rule].append(perm)
            if rule == "random":
                continue
            if rule == "hilbert":
                _, freq = np.unique(order.primary, return_counts=True)
                events[rule].append((len(ids)-len(freq), 0, (freq > 1).sum(), freq[freq > 1].sum()))
            else:
                tie = synthetic_ties(order, boxes)
                events[rule].append((tie.exact_count, tie.near_count, 0, 0))
    gaps = sum(len(x)-1 for x in raw)
    ties = {"random": None}
    for r, rows in events.items():
        t = np.array(rows)
        exact, near, cells, fallback = map(int, t.sum(0))
        ties[r] = dict(gaps=gaps, exact=exact, exact_fraction=exact/gaps,
                       shapes_exact=int((t[:, 0] > 0).sum()),
                       shape_fraction=float((t[:, 0] > 0).mean()))
        if r == "hilbert":
            ties[r].update(colliding_cells=cells, fallback_rows=fallback, near=None)
        else:
            ties[r].update(near=near, near_fraction=near/gaps, shapes_near=int((t[:, 1] > 0).sum()))
    return raw, permutations, np.array(scales), ties


def run(root, out):
    start = perf_counter()
    dataset = root/"wp02/canonical-v1"
    base = root/"wp03/chairs-full-v1"
    lock, allowed = checked(dataset, base, QUERIES)
    bounds = read_checked(base/"prepared.json", HEADER)["bounds"]
    ids, ps = graph(root/"wp03/retrieval-v2", lock)
    raw, permutations, scales, ties = prepare(dataset, lock, allowed, bounds)
    rows = np.concatenate(raw)
    stats, transform = fit(rows)
    config = dict(graph=GRAPH, mapping=MAPPING, queries=QUERIES, header=HEADER,
                  split=lock["split"], bounds=bounds, seed=SEED, rules=RULES,
                  capacity=51, bits=10, protocol="Batch K v1", transform=transform)
    print("input and ordering seconds", perf_counter()-start, flush=True)
    out.mkdir(parents=True, exist_ok=True)
    files, scores = {}, {}
    for rule in RULES:
        tick = perf_counter()
        perm = permutations[rule]
        x = np.stack([pack(stats, a[p]) for a, p in zip(raw, perm)])
        distortion, arrays = p1(x, ids, ps, scales)
        scores[rule] = dict(p1=distortion, p3=p3(x), ties=ties[rule])
        for name, values in zip(("clean", "permutation", "squared", "primary", "padded"),
                                (x.astype("<f4"), np.concatenate(perm).astype("i1"), *arrays)):
            path = out/f"{rule}-{name}.npy"
            files[path.name] = store_array(path, values)
        print(rule, "seconds", perf_counter()-tick, flush=True)
    rankings = {}
    for label, values in {
        "primary": {r: s["p1"]["all"]["ratio"] for r, s in scores.items()},
        "equal": {r: s["p1"]["strata"]["0"]["ratio"] for r, s in scores.items()},
        "padded": {r: s["p1"]["padded"] for r, s in scores.items()},
    }.items():
        for stat in ("median", "p95"):
            rankings[label+"_"+stat] = ranks({r: v[stat] for r, v in values.items()})
    rankings["p3"] = ranks({r: s["p3"]["overall"]["score"] for r, s in scores.items()}, True)
    report = dict(experiment="E-WP03-002 K", groups=len(raw), leaves=len(rows),
                  config=config, config_sha256=digest(config), scores=scores,
                  rankings=rankings, private_sha256=files)
    print("report", save(out/"report.json", report), "seconds", perf_counter()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--root", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    run(args.root, args.output)
