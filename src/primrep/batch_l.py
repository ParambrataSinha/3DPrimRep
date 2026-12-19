"""E-WP03-002 L. Exact training-only P2 for Batch K orderings."""
import argparse
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np

from primrep.batch_d import read_checked, read_shape, save, sha
from primrep.batch_k import QUERIES
from primrep.data.assembly import digest
from primrep.data.chairs import RULES, fit, orders, pack
from primrep.predictors.real_p2 import TIMES, FIELDS, bootstrap, estimate, observe, spectrum, support
from primrep.retrieval.pool import checked
from primrep.retrieval.prepare import canonical, store_array
from primrep.retrieval.verify import require

K_REPORT = "a80163fff81e03bfaff753682c34f16159a016d2d3672cbf0efcbfe7e45ad9cf"
SEED = "3dprimrep-d009c-query-v1"


def validate(groups, refs, queries):
    require(len(groups) == 2950 and len(set(refs)) == len(refs) == 2822
            and len(set(queries)) == len(queries) == 128
            and set(refs).isdisjoint(queries) and set(refs).union(queries) == set(groups),
            "Invalid empirical membership")


def split(counts):
    groups = sorted(counts)
    bins = np.searchsorted([6, 10, 16], [counts[g] for g in groups])
    numer = np.bincount(bins, minlength=4)*128
    sizes, rem = np.divmod(numer, len(groups))
    sizes[np.argsort(-rem, kind="stable")[:128-sizes.sum()]] += 1
    queries = []
    for k, size in enumerate(sizes):
        candidates = [g for g, b in zip(groups, bins) if b == k]
        queries.extend(sorted(candidates, key=lambda g: digest([SEED, g]))[:size])
    refs = sorted(set(groups).difference(queries))
    validate(groups, refs, queries)
    return refs, sorted(queries)


def endpoints(root, out):
    dataset = root/"wp02/canonical-v1"
    lock, allowed = checked(dataset, root/"wp03/chairs-full-v1", QUERIES)
    prev = root/"wp03/chairs-k-v1"
    k = read_checked(prev/"report.json", K_REPORT)
    groups = sorted(lock["members"])
    refs, queries = split(lock["counts"])
    out.mkdir(parents=True, exist_ok=True)
    seal = save(out/"split.json", dict(refs=refs, queries=queries, parent=QUERIES, seed=SEED))
    raw, boxes = {}, {}
    for g in groups:
        key = lock["members"][g][0]
        boxes[g] = canonical(read_shape(dataset, allowed[key]))
        raw[g] = np.array(sorted(tuple(b.features()) for b in boxes[g].values()))
    rc, qc = (np.array([len(raw[g]) for g in ids]) for ids in (refs, queries))
    corners = np.concatenate([b.corners() for g in refs for b in boxes[g].values()])
    bounds = [corners.min(0).tolist(), corners.max(0).tolist()]
    stats, transform = fit(np.vstack([raw[g] for g in refs]))
    full, desc = fit(np.vstack([raw[g] for g in groups]))
    require(desc == k["config"]["transform"], "K transform")
    perm = {r: [] for r in RULES}
    for g in refs + queries:
        ids, views = orders(boxes[g], g, bounds)
        for r in RULES:
            perm[r].append([ids.index(i) for i in views[r].ids])
    config = dict(protocol="D009-C v1", split_sha256=seal, parent=K_REPORT, seed=SEED,
                  ref_transform=transform, ref_bounds=bounds, noise_seed=20261220, draws=32,
                  times=TIMES, bootstrap_replicates=1000, bootstrap_spawn_key=[1],
                  fields=FIELDS, rules=RULES, references=len(rc), queries=len(qc))
    return prev, k, groups, refs+queries, raw, full, stats, perm, rc, qc, config


def paired(bank, perms):
    result = bank.copy()
    for j, p in enumerate(perms):
        n = len(p)
        result[j, :, :n] = bank[j][:, p]
        require(np.array_equal(result[j][:, np.argsort(p)], bank[j, :, :n]), "Noise pairing")
    return result.reshape(len(bank), len(bank[0]), -1)


def matrix(raw, groups, stats, perm):
    x = np.stack([pack(stats, raw[g][p]) for g, p in zip(groups, perm, strict=True)])
    expected = np.arange(51) < np.array([len(raw[g]) for g in groups])[:, None]
    require(np.array_equal(x[..., 12], expected) and not x[~expected].any(), "Presence")
    return x


def summarize(values, qc, rc, draws):
    strata = np.searchsorted([6, 10, 16], qc)
    available = np.stack([mask.sum(1) for mask in
                          (rc < qc[:, None], rc == qc[:, None], rc > qc[:, None])], axis=1)
    summaries, contrasts = {}, {}
    for rule, observations in values.items():
        summaries[rule] = [
            dict(time=t, iv=estimate(data[..., 0], draws), support=support(data, available),
                 strata=[support(data[strata == j], available[strata == j]) for j in range(4)])
            for t, data in zip(TIMES, observations)]
    for a, b in combinations(RULES, 2):
        contrasts[a+"-"+b] = [estimate(d, draws) for d in values[a][..., 0]-values[b][..., 0]]
    return summaries, contrasts, available


def run(root, out):
    start = perf_counter()
    prev, k, groups, ids, raw, full, stats, perms, rc, qc, config = endpoints(root, out)
    files = {"split.json": config["split_sha256"]}

    def store(name, array):
        files[name+".npy"] = store_array(out/(name+".npy"), array)

    bank = np.random.Generator(np.random.PCG64(20261220)).standard_normal((128, 32, 51, 13))
    config["noise_sha256"] = sha256(bank.astype("<f8").tobytes()).hexdigest()
    draws = bootstrap(np.searchsorted([6, 10, 16], qc))
    store("bootstrap", draws)
    store("noise", bank)
    store("counts", np.r_[rc, qc])
    print("prepare seconds", perf_counter()-start, flush=True)
    spectra, obs = {}, {}
    offsets = np.cumsum([len(raw[g]) for g in groups])[:-1]
    for r in RULES:
        tick = perf_counter()

        def prior(name):
            path = prev/f"{r}-{name}.npy"
            require(sha(path) == k["private_sha256"][path.name], "K artifact")
            return np.load(path, allow_pickle=False)

        x = matrix(raw, groups, full, np.split(prior("permutation"), offsets))
        require(np.array_equal(x.astype("<f4"), prior("clean")), "K endpoint mismatch")
        z = matrix(raw, ids, stats, perms[r]).reshape(len(ids), -1)
        store(r+"-ref-query", z)
        store(r+"-permutation", np.concatenate(perms[r]).astype("i1"))
        ref, query = z[:len(rc)], z[len(rc):]
        spectra[r] = dict(primary=spectrum(x.reshape(len(x), -1)),
                          geometry=spectrum(x[..., :12].reshape(len(x), -1)),
                          presence=spectrum(x[..., 12]), matched=spectrum(ref))
        require(spectra[r]["presence"] == spectra[RULES[0]]["presence"], "Presence spectrum")
        mid = perf_counter()
        noise = paired(bank, perms[r][len(rc):])
        obs[r] = np.stack([observe(ref, rc, query, qc, noise, t) for t in TIMES])
        store(r+"-observations", obs[r])
        print(r, "pack and spectra", mid-tick, "empirical", perf_counter()-mid, flush=True)
    empirical, differences, available = summarize(obs, qc, rc, draws)
    store("available", available)
    table = {r: dict(p1=k["scores"][r]["p1"]["all"]["ratio"]["median"],
                     p2=spectra[r]["primary"]["integral"],
                     p3=k["scores"][r]["p3"]["overall"]["score"]) for r in RULES}
    report = dict(experiment="E-WP03-002 L", config=config, config_sha256=digest(config),
                  private_sha256=files, predictors=table, gaussian=spectra,
                  empirical=empirical, differences=differences)
    print("report", save(out/"report.json", report), "elapsed", perf_counter()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--root", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    run(args.root, args.output)
