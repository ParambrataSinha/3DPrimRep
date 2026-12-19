"""Independent read-only Batch I recount. No additional confirmation settings."""
import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np

from primrep.batch_d import read_checked, sha
from primrep.retrieval.batch_i import ready
from primrep.retrieval.cache_i import Pool
from primrep.retrieval.pairs import keys
from primrep.retrieval.verify import require


def restored(pool, stage, record, q, candidates, seal):
    directory = pool.out/stage
    requested = keys(q[:,None], candidates, pool.n)
    missing = np.setdiff1d(np.unique(requested), pool.ids)
    import json
    plan = json.loads((directory/"plan.json").read_bytes())
    require(plan["seal"] == seal and plan["keys"] == sha256(missing.astype("<i8").tobytes()).hexdigest(),
            "Wrong chunk plan")
    data = bytearray()
    for file in sorted(directory.glob("*.bin"), key=lambda p:int(p.name.split("-")[0])):
        offset, digest = file.stem.split("-")
        require(int(offset)*8 == len(data) and sha(file)==digest,"Chunk mismatch")
        data.extend(file.read_bytes())
    require(sha256(data).hexdigest()==record["pairs"]["digest"],"Changed PS values")
    values = np.frombuffer(data, dtype="<f8")
    pool.check(missing,values)
    ids = np.concatenate([pool.ids,missing])
    order = ids.argsort()
    pool.ids = ids[order]
    pool.values = np.concatenate([pool.values,values])[order]
    return pool.values[np.searchsorted(pool.ids,requested)]


def panel(pool, sl, stage, seal, digest, lengths, prepared):
    record = read_checked(pool.out/(stage+".json"),digest)
    audit = read_checked(pool.out/stage/"audit.json", record["audit"])
    require(record["prepared"]==prepared and list(record["results"])==list(map(str,lengths)),
            "Configuration mismatch")
    if stage=="confirmation":
        require(record["calibration"]==seal, "Selection mismatch")
    q = pool.queries(stage)
    require(q.tolist()==audit["q"],"Panel changed")
    candidates = pool.others(q)
    distances = restored(pool,stage,record,q,candidates,seal)
    for row,i in enumerate(q):
        lookup = dict(zip(candidates[row].tolist(),distances[row].tolist()))
        gold = sorted(lookup,key=lookup.get)[:10]
        require(gold==audit["gold"][row],"Wrong reference")
        for length in lengths:
            recovered = sorted(sl[i,:length].tolist(),key=lambda j:(lookup[j],j))[:10]
            require(recovered==audit["rows"][str(length)][row],"Wrong reranking")
            hits = len(set(gold)&set(recovered))
            require(hits==record["results"][str(length)]["hits"][row],"Wrong hits")
    passing = []
    for length in lengths:
        item = record["results"][str(length)]
        hits = item["hits"]
        strata = [sum(hits[i:i+16]) for i in range(0,64,16)]
        ok = sum(hits)>=608 and sum(x>=8 for x in hits)>=58 and min(strata)>=136
        require(item["passed"]==ok and sum(hits)==item["recovered"] and strata==item["stratum_hits"],
                "Gate mismatch")
        if ok:
            passing.append(length)
    chosen = min(passing,default=None)
    if stage=="calibration":
        require(record["selected"]==chosen,"Wrong selection")
        read_checked(pool.out/stage/"timing.json",record["timing"])
    print(stage,chosen)
    return chosen

def verify(pool, seals):
    prepared, cal, *later = seals
    sl, sd = ready(pool,prepared)
    features = np.load(pool.out/"features.npy",allow_pickle=False)
    for i, row in enumerate(features):
        d = np.linalg.norm(features-row,axis=1)
        d[i] = np.inf
        chosen = np.argsort(d,kind="stable")[:513]
        require(np.array_equal(chosen,sl[i]) and np.allclose(d[chosen],sd[i],rtol=1e-12,atol=1e-12),
                "Descriptor ranking mismatch")
    length = panel(pool,sl,"calibration",prepared,cal,[256,384,512],prepared)
    if not later:
        return
    require(length is not None,"Calibration failed")
    confirmed = panel(pool,sl,"confirmation",cal,later[0],[length],prepared)
    if not confirmed:
        require(not (pool.out/"production").exists() and not (pool.out/"graph.npz").exists(),
                "Blocked graph")
    if len(later)>1:
        require(confirmed==length,"Confirmation failed")
        graph(pool,sl,sd,length,later[0],later[1])


def graph(pool,sl,sd,length,seal,digest):
    report = read_checked(pool.out/"production.json",digest)
    require(sha(pool.out/"graph.npz")==report["graph"] and report["confirmation"]==seal,
            "Wrong graph")
    require(read_checked(pool.out/"members.json",report["mapping"])==pool.lock["members"],
            "Membership")
    q = np.arange(pool.n)
    candidates = sl[:,:length]
    values = restored(pool,"production",report,q,candidates,seal)
    with np.load(pool.out/"graph.npz",allow_pickle=False) as g:
        require(g["groups"].tolist()==pool.groups and g["length"]==length,"Wrong nodes")
        ids, ps, desc = g["neighbours"],g["ps"],g["descriptor"]
        for i in q:
            ranked = sorted(zip(values[i],candidates[i],sd[i,:length]))[:10]
            require(ranked==list(zip(ps[i],ids[i],desc[i])) and i not in ids[i]
                    and len(set(ids[i]))==10,"Invalid graph row")
        pool.oracle(q,ids[:,:1],ps[:,:1])
        print("Verified edges",ids.size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root","old","parent","surface","out"):
        parser.add_argument(name,type=Path)
    parser.add_argument("seals",nargs="+")
    args = parser.parse_args()
    seals = vars(args).pop("seals")
    verify(Pool(**vars(args)),seals)
