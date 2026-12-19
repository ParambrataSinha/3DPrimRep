"""E-WP03-005. Training-only comparison with immutable stage records."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
import multiprocessing

import numpy as np

from primrep.batch_d import read_shape, read_checked, save, sha
from primrep.retrieval import sample_g, surface_h, stability_f, gate
from primrep.retrieval.prepare import canonical
from primrep.retrieval.pairs import keys, cached, commit
from primrep.retrieval.verify import require, restore

SAMPLING = "8979c29d7deb993e519128498a5dcdefa48c5275820cf64295af5d0d39413a5f"
VERDICT = "016ce0e6d4ae3debfce5cc6f448dc53a7832eee3d2da104ca1f0f8ff8d758100"
BUDGETS = (2048, 4096)


def load(root, old, parent, prior, out):
    lock, allowed, files, previous = sample_g.inputs(root, old, parent)
    header = read_checked(prior / "sampling.json", SAMPLING)
    report = read_checked(prior / "stability.json", VERDICT)
    files["points4096.npy"] = sha(prior / "points4096.npy")
    require(files == header["files"], "Changed samples")
    audit = read_checked(prior / "stability/audit.json", report["audit"])
    groups = list(lock["members"])
    q = np.array([groups.index(g) for g in lock["stability"]])
    require(q.tolist() == audit["query"] and not set(lock["stability"]) &
            set(lock["confirmation"]), "Panel mismatch")
    targets = [surface_h.Target(canonical(read_shape(root, allowed[members[0]])).values())
               for members in lock["members"].values()]
    n = len(groups)
    candidates = np.array([[j for j in range(n) if i != j] for i in q])
    pairs, inverse = np.unique(keys(q[:, None], candidates, n), return_inverse=True)
    paths = [parent / "points2048.npy", prior / "points4096.npy"]
    reference = []
    for p, v, budget in zip((parent, prior), (previous, report), BUDGETS):
        pp = restore(p / "stability", v["pairs"], set(pairs), budget)
        reference.append([pp[k] for k in pairs])
    identity = dict(experiment="E-WP03-005", estimator="PS", budgets=BUDGETS,
                    prior=VERDICT, sampling=SAMPLING, panel=sample_g.PANEL,
                    code={p.name: sha(p) for p in map(Path, (__file__, surface_h.__file__,
                                                             stability_f.__file__, gate.__file__))})
    out.mkdir(exist_ok=True, parents=True)
    if any(out.iterdir()) and not (out / "identity.json").exists():
        raise ValueError("Use an isolated PS cache")
    token = save(out / "identity.json", identity)
    return (token, targets, paths, q, candidates, pairs, inverse.reshape(candidates.shape),
            np.asarray(reference).T, audit)


def clouds(paths):
    return [np.load(p, mmap_mode="r", allow_pickle=False) for p in paths]


def evaluate(targets, samples, key, check=False):
    i, j = divmod(int(key), len(targets))
    return [surface_h.distance(targets[i], targets[j], points[i], points[j], check)
            for points in samples]


def verify_edges(targets, samples, pairs, values):
    for key, row in zip(pairs, values, strict=True):
        i, j = divmod(int(key), len(targets))
        tol = max(targets[i].scale, targets[j].scale) * 1e-12
        require(np.allclose(evaluate(targets, samples, key, True), row, atol=tol, rtol=0),
                "Worker disagreement")


def integrity(targets, pairs, pp, ps):
    n = len(targets)
    scale = np.array([t.scale for t in targets])
    tol = 1e-12 * np.maximum(scale[pairs // n], scale[pairs % n])[:, None]
    require(np.isfinite(ps).all() and (ps >= 0).all() and (ps <= pp + tol).all(),
            "Invalid distance or sampled upper bound")
    return dict(zeros=(ps == 0).sum(0).tolist(),
                near=((ps > 0) & (ps <= tol)).sum(0).tolist(),
                transitions=int(((ps[:, 0] == 0) != (ps[:, 1] == 0)).sum()))


def paired(pp, ps):
    excess = pp - ps
    def change(v):
        return float(np.mean(v[:, 0] - v[:, 1]))
    return dict(pp_change=change(pp), ps_change=change(ps), excess_change=change(excess),
                mean_excess=excess.mean(0).tolist(),
                relative=stability_f.distribution(abs(ps[:, 0] - ps[:, 1]) / ps[:, 0]))


def h2(out, data):
    token, targets, paths, q, _, pairs, _, pp, audit = data
    samples = clouds(paths)
    n = len(targets)
    original = keys(q[:, None], np.array(audit["original"]), n).ravel()
    historical = pp[np.searchsorted(pairs, original)]
    require(np.array_equal(historical, np.stack([audit["before"], audit["after"]], -1)
                           .reshape(-1, 2)), "Historical pairing")
    start = perf_counter()
    ps = np.array([evaluate(targets, samples, key) for key in original])
    elapsed = perf_counter() - start
    counts = np.array([len(t.boxes) for t in targets])
    def work(k):
        return int((counts[k // n] + counts[k % n]).sum())
    estimate = elapsed * work(pairs) / work(original) / 4
    print("Serial seconds, projected seconds", elapsed, estimate, flush=True)
    checks = integrity(targets, original, historical, ps)
    verify_edges(targets, samples, original, ps)
    record = dict(identity=token, checks=checks, original_work=work(original),
                  search_work=work(pairs), evidence=save(out / "matched.json",
                  dict(keys=original.tolist(), pp=historical.tolist(), ps=ps.tolist())))
    if not any(checks["zeros"] + checks["near"]):
        record.update(overall=paired(historical, ps))
        for name, width in (("query", 10), ("strata", 40)):
            record[name] = [paired(historical[i:i+width], ps[i:i+width])
                            for i in range(0, 160, width)]
    print(save(out / "h2.json", record), checks, record.get("overall"))
    if not (out / "timing.json").exists():
        save(out / "timing.json", dict(serial=elapsed, projected=estimate))


def init_worker(targets, paths):
    global state
    state = targets, clouds(paths)


def chunk(part):
    return np.asarray([evaluate(*state, k) for k in part], dtype="<f8")


def search(out, data, h2_hash, timing_hash):
    token, targets, paths, q, candidates, pairs, inverse, pp, audit = data
    matched = read_checked(out / "h2.json", h2_hash)
    timing = read_checked(out / "timing.json", timing_hash)
    require(matched["identity"] == token and "overall" in matched and
            timing["projected"] <= 1800, "H2 review required")
    read_checked(out / "matched.json", matched["evidence"])
    directory = out / "ps"
    directory.mkdir(exist_ok=True)
    save(directory / "plan.json", dict(identity=token, h2=h2_hash, timing=timing_hash,
                                       chunk=256, pairs=pairs.tolist()))
    ps = np.empty_like(pp)
    jobs = []
    for i in range(0, len(pairs), 256):
        part = pairs[i:i+256]
        saved = cached(directory, i, 2 * len(part))
        if saved is None:
            jobs.append((i, part))
        else:
            ps[i:i+len(part)] = saved.reshape(-1, 2)
    start = perf_counter()
    if jobs:
        with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn"),
                                 initializer=init_worker, initargs=(targets, paths)) as pool:
            for (i, part), row in zip(jobs, pool.map(chunk, (p for _, p in jobs)), strict=True):
                commit(directory, i, row)
                ps[i:i+len(part)] = row
    print("New pairs, seconds", sum(len(p) for _, p in jobs), perf_counter()-start, flush=True)
    checks = integrity(targets, pairs, pp, ps)
    save(out / "checks.json", checks)
    require(not any(checks["zeros"] + checks["near"]), "Zero or near-zero review")
    low, high = (ps[:, b][inverse] for b in range(2))
    original, before, tie1 = gate.rank(candidates, low)
    reference, _, tie2 = gate.rank(candidates, high)
    cols = original - (original > q[:, None])
    require(np.array_equal(np.take_along_axis(candidates, cols, 1), original), "Wrong edges")
    after = np.take_along_axis(high, cols, 1)
    positions = high.argsort(axis=1, kind="stable").argsort(axis=1) + 1
    ranks = np.take_along_axis(positions, cols, 1)
    selected = keys(q[:, None], original, len(targets)).ravel()
    verify_edges(targets, clouds(paths), selected, ps[np.searchsorted(pairs, selected)])
    result = stability_f.grade(before, after, ranks)
    result.update(identity=token, checks=checks, boundary=[int(tie1.sum()), int(tie2.sum())],
                  agreement=[gate.overlaps(a, audit[b]) for a, b in
                             ((original, "original"), (reference, "reference"))],
                  queries=[dict(hits=int((r <= 10).sum()), relative=stability_f.distribution(abs(x-y)/x))
                           for x,y,r in zip(before,after,ranks)],
                  evidence=save(out / "audit.json", dict(query=q.tolist(), original=original.tolist(),
                      reference=reference.tolist(), before=before.tolist(), after=after.tolist(),
                      ranks=ranks.tolist())))
    print(save(out / "h3.json", result), result["gates"], result["overall"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "old", "parent", "prior", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--search", nargs=2)
    args = parser.parse_args()
    hashes = vars(args).pop("search")
    data = load(**vars(args))
    if hashes:
        search(args.out, data, *hashes)
    else:
        h2(args.out, data)
