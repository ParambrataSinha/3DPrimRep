"""Audit exhaustive query panels, retaining stable group-ID order on ties."""

import argparse
import json
from pathlib import Path

import numpy as np

from primrep.batch_d import save, sha
from primrep.retrieval.pairs import Cache, keys
from primrep.retrieval.pool import checked
from primrep.retrieval.prepare import read_features


LADDER = (64,128,256)


def rank(ids, distances):
    if ids.shape != distances.shape or ids.shape[1] < 11 or not np.isfinite(distances).all():
        raise ValueError("Insufficient or invalid candidates")
    order = np.lexsort((ids, distances), axis=1)
    fetch = lambda a: np.take_along_axis(a, order[:, :11], axis=1)
    numbers = fetch(distances)
    return fetch(ids)[:, :10], numbers[:, :10], numbers[:,9] == numbers[:,10]


def assess(hits, populations):
    hits = np.asarray(hits)
    if hits.shape != (64,) or np.any((hits < 0) | (hits > 10)):
        raise ValueError("Expected 64 top-ten overlaps")
    strata = hits.reshape(4,16).sum(1)
    good = int(np.sum(hits >= 8))
    return dict(recovered=int(hits.sum()), coverage=good, stratum_hits=strata.tolist(),
                mean=float(hits.mean()/10), weighted=float(np.average(strata/160,weights=populations)),
                passed=bool(hits.sum() >= 608 and good >= 58 and strata.min() >= 136))


def exhaust(q, n, cache, stage, budget):
    ids = np.broadcast_to(np.arange(n), (len(q),n))
    ids = ids[ids != q[:,None]].reshape(len(q),n-1)
    pair_ids = keys(q[:,None], ids, n)
    cost = cache.measure(stage, pair_ids, budget)
    distances = cache.get(pair_ids)
    return (*rank(ids,distances),cost,ids,distances)


def overlaps(a,b):
    return [len(set(x).intersection(y)) for x,y in zip(a,b,strict=True)]


def validate(out, stage, lock, q, cache, lengths):
    sl = np.load(out/"shortlist.npy",allow_pickle=False)
    sd = np.load(out/"distances.npy",allow_pickle=False)
    n = len(sl)
    gold, values, boundary, cost, _, _ = exhaust(q, n, cache, stage, 512)
    results, details = {}, {}
    for length in lengths:
        candidates = sl[q,:length]
        d = cache.get(keys(q[:,None],candidates,n))
        ids, cd, ties = rank(candidates,d)
        hits = overlaps(ids, gold)
        results[str(length)] = dict(assess(hits, lock["strata"]),
                                    shortlist_boundary=int(sum(sd[q,length-1] == sd[q,length])),
                                    rerank_boundary=int(sum(ties)))
        details[str(length)] = dict(hits=hits, ids=ids.tolist(),cd=cd.tolist())
    evidence = save(out/stage/"audit.json", dict(query=q.tolist(), reference=gold.tolist(),
                    distances=values.tolist(), recovered=details))
    return dict(lengths=results, reference_boundary=int(sum(boundary)),
                pairs=cost, evidence=evidence)


def stability(out, q, n, base, identity, workers):
    high = Cache(out,identity,workers)
    ref, _, boundary, cost, ids, d = exhaust(q,n,high,"stability",1024)
    low = base.get(keys(q[:,None],ids,n))
    original, values, _, = rank(ids,low)
    hits = overlaps(original,ref)
    positions = np.argsort(d,axis=1,kind="stable").argsort(axis=1) + 1
    cols = original - (original > q[:,None])
    new_ranks = np.take_along_axis(positions,cols,axis=1)
    new_d = np.take_along_axis(d,cols,axis=1)
    delta = new_d - values
    evidence = save(out/"stability"/"audit.json", dict(query=q.tolist(), hits=hits,
                    original=original.tolist(), reference=ref.tolist(), before=values.tolist(),
                    after=new_d.tolist(), new_ranks=new_ranks.tolist()))
    return dict(hits=hits, mean=float(np.mean(hits)/10), pairs=cost,
                stratum_hits=np.asarray(hits).reshape(4,4).sum(1).tolist(),
                boundary=int(sum(boundary)), worst_new_rank=int(new_ranks.max()),
                mean_distance_shift=float(delta.mean()), median_absolute_shift=float(np.median(abs(delta))),
                maximum_absolute_shift=float(abs(delta).max()), evidence=evidence)


def run(root, out, panel_hash, prepared, workers, action):
    lock, _ = checked(root,out,panel_hash)
    read_features(out,panel_hash,prepared)
    groups = list(lock["members"])
    index = {g:i for i,g in enumerate(groups)}
    select = lambda name: np.array([index[g] for g in lock[name]])
    identity = dict(panel=panel_hash, prepared=prepared, gate=sha(Path(__file__)))
    base = Cache(out,identity,workers)
    cal = validate(out, "calibration",lock,select("calibration"),base,LADDER)
    length = next((x for x in LADDER if cal["lengths"][str(x)]["passed"]), None)
    result = dict(inputs=identity, calibration=cal, selected=length)
    save(out/"calibration.json",result)
    print(json.dumps(cal), "selected", length, flush=True)
    sample = stability(out, select("stability"),len(groups),base,identity,workers)
    save(out/"stability.json",sample)
    print(json.dumps(sample),flush=True)
    if length is None or action == "calibrate":
        return
    conf = validate(out,"confirmation",lock,select("confirmation"),base,[length])
    save(out/"confirmation.json",conf)
    print(json.dumps(conf),flush=True)
    if not conf["lengths"][str(length)]["passed"] or action == "confirm":
        return
    from primrep.retrieval.graph import produce
    produce(out, lock, base, length, identity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("calibrate","confirm","produce"))
    parser.add_argument("root",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("panel")
    parser.add_argument("prepared")
    parser.add_argument("--workers",type=int,default=4)
    args = parser.parse_args()
    run(args.root,args.output,args.panel,args.prepared,args.workers,args.action)
