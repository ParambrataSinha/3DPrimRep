"""E-WP03-007. Fixed-512 chair retrieval, distinct from the Batch I selection."""
import argparse
from collections import Counter
import io
from pathlib import Path

import numpy as np

from primrep.batch_d import read_checked, save, sha
from primrep.data.assembly import digest
from primrep.retrieval import batch_i, gate, panel_f, verify_i
from primrep.retrieval.cache_i import Pool
from primrep.retrieval.verify import require
from primrep.wp02 import atomic_write

MANIFEST = "90c72f653a5216483d6d446e43afa0ada2ceeca0cd43b3cf7468144806d3ea48"
SEED = "3dprimrep-wp03-confirmation-v3"
LENGTH = 512


def fresh(counts, calibration, first, second):
    spent = set(calibration + first + second)
    require(len(spent) == 192 and spent <= counts.keys(), "Invalid prior panels")
    strata = [[] for _ in range(4)]
    for g, n in counts.items():
        if g not in spent:
            strata[(n > 6) + (n > 10) + (n > 16)].append(g)
    require(min(map(len, strata)) >= 16, "Insufficient fresh groups")
    return [g for row in strata for g in sorted(row, key=lambda g: digest([SEED, g]))[:16]]


def historical(pool, sl, prepared, cal, seal):
    record = read_checked(pool.out/"calibration.json", cal)
    require(record["selected"] == 384, "Historical selection changed")
    # Recount from the archived PS chunks without examining other lengths on spent panels.
    verify_i.panel(pool, sl, "calibration", prepared, cal, [256,384,512], prepared)
    result = record["results"]["512"]
    require(result["passed"] and result["recovered"] == 620 and result["coverage"] == 61
            and result["stratum_hits"] == [158,154,159,149], "512 recount failed")
    old = read_checked(pool.out/"confirmation.json", seal)
    require(old["calibration"] == cal and list(old["results"]) == ["384"]
            and not old["results"]["384"]["passed"], "Historical failure lost")
    batch_i.restore(pool, "confirmation", seal, cal)
    timing = read_checked(pool.out/"calibration/timing.json", record["timing"])
    return timing["seconds"] / timing["measured"] * (186720 + pool.n * LENGTH)


def setup(root, old, parent, surface, prior, out, lock_hash=None):
    m = read_checked(Path("results/E-WP03-006-manifest.json"), MANIFEST)
    for name, value in m["private_sha256"].items():
        require(sha(prior/name) == value, "Historical cache mismatch")
    for name, value in m["inputs_sha256"].items():
        if name.startswith("src/"):
            require(sha(Path(__file__).parents[2]/name) == value, "Historical source mismatch")
    seals = m["private_sha256"]
    prepared = seals["prepared.json"]
    pool = Pool(root, old, parent, surface, prior)
    sl, sd = batch_i.ready(pool, prepared)
    projected = historical(pool, sl, prepared, seals["calibration.json"], seals["confirmation.json"])
    require(0 < projected <= 1800, "Review projected runtime")
    original = read_checked(old/"queries.json", panel_f.PREVIOUS)
    panel = fresh(pool.lock["counts"], pool.lock["calibration"], original["confirmation"],
                  pool.lock["confirmation"])
    pool.lock["confirmation"] = panel
    pool.out = out
    plan = dict(experiment="E-WP03-007", prior=MANIFEST, prepared=prepared,
                calibration=seals["calibration.json"], length=LENGTH, seed=SEED,
                projected=projected, confirmation=panel, code=sha(Path(__file__)))
    if lock_hash is None:
        out.mkdir(exist_ok=True, parents=True)
        require(not any(out.iterdir()) or (out/"fixed.json").exists(), "Dirty destination")
        print("Historical 512 verified. Projected seconds", projected,
              "Fixed", save(out/"fixed.json", plan))
    else:
        require(read_checked(out/"fixed.json",lock_hash)==plan,"Changed freeze")
    return pool, sl, sd, prepared


def confirm(pool, sl, sd, prepared, seal):
    stage = "confirmation"
    q = pool.queries(stage)
    others = pool.others(q)
    d, stats, _, _ = pool.measure(stage, q, others, seal)
    gold, base, ties = gate.rank(others, d)
    pool.oracle(q, gold, base)
    candidates = sl[q, :LENGTH]
    cols = candidates - (candidates > q[:,None])
    require(np.array_equal(np.take_along_axis(others,cols,1),candidates), "Wrong candidate")
    ids, values, boundary = gate.rank(candidates,np.take_along_axis(d,cols,1))
    metrics = batch_i.score(gold,base,ids,values,pool.lock["strata"])
    require(metrics["hits"] == gate.overlaps(gold,candidates), "Shortlist inconsistency")
    counts = np.array([pool.lock["counts"][g] for g in pool.groups])
    misses = 640 - metrics["recovered"]
    weakest = 50 - sum(sorted(metrics["hits"])[:5])
    metrics.update(descriptor_ties=int(sum(sd[q,LENGTH-1]==sd[q,LENGTH])),
                   ps_ties=int(boundary.sum()), weakest_five_misses=weakest,
                   weakest_share=weakest/misses if misses else None,
                   count_difference_histogram=dict(Counter(map(int,abs(counts[q,None]-counts[ids]).ravel()))))
    audit = save(pool.out/stage/"audit.json",dict(q=q.tolist(),gold=gold.tolist(),
                                                  rows={"512":ids.tolist()}))
    record = dict(prepared=prepared, calibration=seal, results={"512":metrics}, pairs=stats,
                  audit=audit, reference_ties=int(ties.sum()))
    print("Confirmation", save(pool.out/"confirmation.json",record),metrics)


def eligible(record, prepared, seal):
    require(record["prepared"]==prepared and record["calibration"]==seal
            and list(record["results"])==["512"], "Configuration mismatch")
    r = record["results"]["512"]
    require(r["passed"] and gate.assess(r["hits"],[887,1003,915,145])["passed"],
            "Failed confirmation")
    return LENGTH


def produce(pool, prepared, sl, sd, cal_hash, conf_hash):
    out = pool.out
    conf = read_checked(out/"confirmation.json",conf_hash)
    length = eligible(conf,prepared,cal_hash)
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



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root","old","parent","surface","prior","out"):
        parser.add_argument(name,type=Path)
    parser.add_argument("stage",choices=["lock","confirm","verify","produce","audit"])
    parser.add_argument("seals",nargs="*")
    args = parser.parse_args()
    stage = vars(args).pop("stage")
    seals = vars(args).pop("seals")
    require(len(seals)==dict(lock=0,confirm=1,verify=2,produce=2,audit=3)[stage], "Wrong seals")
    pool, sl, sd, prepared = setup(**vars(args), lock_hash=seals[0] if seals else None)
    if stage == "confirm":
        confirm(pool, sl, sd, prepared, seals[0])
    elif stage != "lock":
        length = verify_i.panel(pool,sl,"confirmation",seals[0],seals[1],[512],prepared)
        if length is None:
            require(stage=="verify" and not (pool.out/"production").exists()
                    and not (pool.out/"graph.npz").exists(), "Graph blocked")
        elif stage=="produce":
            produce(pool,prepared,sl,sd,*seals)
        elif stage=="audit":
            verify_i.graph(pool,sl,sd,length,seals[1],seals[2])
