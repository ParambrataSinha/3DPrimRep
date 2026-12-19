"""E-WP03-006. Separate commands for preparation, calibration, confirmation and production."""
import argparse
from collections import Counter
import io
from pathlib import Path
from time import perf_counter

import numpy as np

from primrep.batch_d import read_checked, save, sha
from primrep.retrieval import gate, geometry, surface_h
from primrep.retrieval.cache_i import Pool
from primrep.retrieval.prepare import store_array
from primrep.retrieval.verify import require
from primrep.wp02 import atomic_write

LADDER = (256, 384, 512)


def prepare(pool):
    out = pool.out
    out.mkdir(parents=True, exist_ok=True)
    require(not any(out.iterdir()) or (out/"lock.json").exists(), "Dirty destination")
    token = save(out/"lock.json", pool.identity)
    print("Lock", token, flush=True)
    basis = np.load(pool.old/"basis.npy", allow_pickle=False)
    corners = np.vstack([b.corners() for t in pool.targets for b in t.boxes])
    require(np.array_equal(geometry.grid(corners.min(0), corners.max(0)), basis), "Training grid")
    start = perf_counter()
    features = np.stack([t.distances(basis) for t in pool.targets])
    print("Descriptor seconds", perf_counter()-start)
    for t, f in zip(pool.targets, features):
        require(np.allclose(t.rectangles(basis), f, rtol=0, atol=1e-12*t.scale), "Grid oracle")
        require(np.array_equal(surface_h.Target(list(reversed(t.boxes))).distances(basis), f),
                "Permutation dependence")
    start = perf_counter()
    ids, sd = geometry.shortlist(features, length=max(LADDER))
    print("Shortlist seconds", perf_counter()-start)
    files = {k:store_array(out/k, v) for k,v in (("features.npy",features),
             ("ids.npy",ids),("sd.npy",sd),("basis.npy",basis))}
    print("Prepared",save(out/"prepared.json",dict(lock=token, files=files)))


def describe(x):
    return np.percentile(x, [50,95,100]).tolist()


def score(gold, base, ids, values, strata):
    hits = gate.overlaps(ids, gold)
    delta = values - base
    require(np.all(delta >= 0), "Negative inflation")
    missed = Counter(k for row, found in zip(gold, ids)
                     for k, i in enumerate(row, 1) if i not in found)
    return dict(gate.assess(hits, strata), hits=hits, minimum=min(hits),
                first=sum(int(row[0] in found) for row,found in zip(gold,ids)),
                local=sum(gate.overlaps(gold[:,:3], ids)), missed=dict(missed),
                absolute=describe(delta), relative=describe(delta/base))


def choose(results):
    return next((k for k in LADDER if results[str(k)]["passed"]), None)


def eligible(cal, prepared, conf=None, seal=None):
    length = choose(cal["results"])
    require(cal["prepared"] == prepared and length and cal["selected"] == length
            and cal["projected"] <= 1800, "Calibration or budget blocks progression")
    if conf is not None:
        require(conf["prepared"] == prepared and conf["calibration"] == seal
                and list(conf["results"]) == [str(length)]
                and conf["results"][str(length)]["passed"], "Confirmation blocks graph")
    return length


def panel(pool, prepared, sl, sd, cal_hash=None):
    stage = "confirmation" if cal_hash else "calibration"
    lengths = LADDER
    if cal_hash:
        cal = read_checked(pool.out/"calibration.json",cal_hash)
        lengths = [eligible(cal, prepared)]
    q = pool.queries(stage)
    others = pool.others(q)
    d, stats, elapsed, measured = pool.measure(stage,q,others,cal_hash or prepared)
    gold, base, ties = gate.rank(others,d)
    pool.oracle(q,gold,base)
    results, rows = {}, {}
    previous = np.zeros(len(q))
    for length in lengths:
        candidates = sl[q,:length]
        cols = candidates - (candidates > q[:,None])
        require(np.array_equal(np.take_along_axis(others,cols,1),candidates), "Wrong candidate")
        ids, values, boundary = gate.rank(candidates,np.take_along_axis(d,cols,1))
        metrics = score(gold,base,ids,values,pool.lock["strata"])
        require(metrics["hits"] == gate.overlaps(gold,candidates)
                and np.all(metrics["hits"] >= previous), "Shortlist consistency")
        previous = np.array(metrics["hits"])
        results[str(length)] = dict(metrics, descriptor_ties=int(sum(sd[q,length-1]==sd[q,length])),
                                    ps_ties=int(boundary.sum()))
        rows[str(length)] = ids.tolist()
    path = pool.out/stage
    audit = save(path/"audit.json",dict(q=q.tolist(),gold=gold.tolist(),rows=rows))
    record = dict(prepared=prepared, calibration=cal_hash, results=results, pairs=stats,
                  audit=audit, reference_ties=int(ties.sum()))
    if not cal_hash:
        length = choose(results)
        timing = path/"timing.json"
        if not timing.exists():
            require(measured > 0, "Missing original throughput")
            save(timing,dict(seconds=elapsed, measured=measured))
        import json
        rate = json.loads(timing.read_bytes())
        projection = rate["seconds"]/rate["measured"]*(182624+pool.n*(length or 0))
        record.update(selected=length, projected=projection, timing=sha(timing))
        print("Selected",length,"projected",projection)
    print(stage,save(pool.out/(stage+".json"),record))
    for k,v in results.items():
        print(k,v["recovered"],v["coverage"],v["stratum_hits"],v["passed"])


def produce(pool, prepared, sl, sd, cal_hash, conf_hash):
    out = pool.out
    cal = read_checked(out/"calibration.json",cal_hash)
    conf = read_checked(out/"confirmation.json",conf_hash)
    length = eligible(cal,prepared,conf,cal_hash)
    q = np.arange(pool.n)
    candidates = sl[:,:length]
    d, stats, _, _ = pool.measure("production",q,candidates,conf_hash)
    ids, values, ties = gate.rank(candidates,d)
    pool.oracle(q,ids[:,:1],values[:,:1])
    counts = np.array([pool.lock["counts"][g] for g in pool.groups])
    index = np.lexsort((candidates,d),axis=1)[:,:10]
    descriptor = np.take_along_axis(sd,index,axis=1)
    boundary = sd[:,length-1] == sd[:,length]
    require(ids.shape == (2950,10) and not np.any(ids==q[:,None]), "Invalid graph")
    mapping = save(out/"members.json", pool.lock["members"])
    stream = io.BytesIO()
    np.savez(stream,groups=pool.groups,neighbours=ids,ps=values,descriptor=descriptor,
             rank=np.arange(1,11),counts=counts,neighbour_counts=counts[ids],length=length,
             ps_tie=ties,descriptor_tie=boundary,prepared=prepared,calibration=cal_hash,
             confirmation=conf_hash,mapping=mapping,split=pool.lock["split"])
    path = out/"graph.npz"
    if path.exists():
        require(path.read_bytes()==stream.getvalue(),"Graph changed")
    else:
        atomic_write(path,stream.getvalue())
    diff = abs(counts[:,None]-counts[ids])
    result = dict(prepared=prepared, calibration=cal_hash, confirmation=conf_hash,
                  graph=sha(path),mapping=mapping,length=length,pairs=stats,
                  edges=ids.size,groups=len(ids),descriptor_ties=int(boundary.sum()),
                  ps_ties=int(ties.sum()),cardinality=dict(Counter(map(int,diff.ravel()))),
                  reciprocal=sum(int(i in ids[j]) for i,row in enumerate(ids) for j in row))
    print("Production",save(out/"production.json",result),result)


def ready(pool, prepared):
    header = read_checked(pool.out/"prepared.json",prepared)
    require(read_checked(pool.out/"lock.json",header["lock"])==pool.identity,"Identity changed")
    for name,digest in header["files"].items():
        require(sha(pool.out/name)==digest,"Changed descriptor")
    return [np.load(pool.out/name,allow_pickle=False) for name in ("ids.npy","sd.npy")]


def restore(pool, stage, digest, seal):
    record = read_checked(pool.out/(stage+".json"),digest)
    read_checked(pool.out/stage/"audit.json",record["audit"])
    q = pool.queries(stage)
    _, stats, _, _ = pool.measure(stage,q,pool.others(q),seal,restore=True)
    require(stats==record["pairs"],"Changed panel cache")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root","old","parent","surface","out"):
        parser.add_argument(name,type=Path)
    parser.add_argument("stage",choices=["prepare","calibration","confirmation","production"])
    parser.add_argument("seals",nargs="*")
    args = parser.parse_args()
    stage = vars(args).pop("stage")
    seals = vars(args).pop("seals")
    pool = Pool(**vars(args))
    if stage == "prepare":
        prepare(pool)
    else:
        prepared = seals[0]
        sl, sd = ready(pool,prepared)
        if stage != "calibration":
            restore(pool,"calibration",seals[1],prepared)
        if stage == "production":
            restore(pool,"confirmation",seals[2],seals[1])
            produce(pool,prepared,sl,sd,*seals[1:])
        else:
            require(len(seals)==(1 if stage=="calibration" else 2),"Wrong gate seals")
            panel(pool,prepared,sl,sd,*seals[1:])
