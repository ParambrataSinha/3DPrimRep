"""Independent read-only recount of the locked E-WP03-001 evidence."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

from primrep.retrieval.pool import checked
from primrep.retrieval.prepare import read_features


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def restore(directory, expected, required, budget):
    """Decode saved chunks without calling the production retrieval functions."""
    plan = json.loads((directory/"plan.json").read_bytes())
    ordered = sorted(required)
    require(plan["count"] == len(ordered) and plan["budget"] == budget, "Plan mismatch")
    require(sha256(np.asarray(ordered,dtype="<i8").tobytes()).hexdigest() == plan["keys"],
            "Pair identity mismatch")
    chunks = sorted(directory.glob("*.bin"), key=lambda p:int(p.name.split("-")[0]))
    payload = bytearray()
    for path in chunks:
        start, checksum = path.stem.split("-")
        data = path.read_bytes()
        require(int(start)*8 == len(payload) and sha256(data).hexdigest() == checksum,
                "Chunk corruption")
        payload.extend(data)
    require(sha256(payload).hexdigest() == expected["values"], "Distance digest mismatch")
    values = np.frombuffer(payload, dtype="<f8")
    require(len(values) == len(ordered) and np.isfinite(values).all() and np.all(values >= 0),
            "Wrong distance array")
    return dict(zip(ordered, values, strict=True))


def verify(root,out,panel_hash,prepared):
    lock, _ = checked(root,out,panel_hash)
    read_features(out,panel_hash,prepared)
    groups = sorted(lock["members"])
    n = len(groups)
    read = lambda name: json.loads((out/name).read_bytes())
    cal, conf, stable = (read(k+".json") for k in ("calibration","confirmation","stability"))
    length = str(cal["selected"])
    require(list(conf["lengths"]) == [length], "Unexpected confirmation lengths")
    clouds = np.load(out/"points512.npy",allow_pickle=False,mmap_mode="r")
    sl_all = np.load(out/"shortlist.npy",mmap_mode="r",allow_pickle=False)
    def key(i,j):
        return min(i,j)*n + max(i,j)
    distances, diagnostics = {}, {}
    for stage, report in (("calibration",cal["calibration"]), ("confirmation",conf),
                          ("stability",stable)):
        queries = [groups.index(g) for g in lock[stage]]
        audit = read(stage+"/audit.json")
        require(queries == audit["query"], "Wrong panel")
        require(sha256((out/stage/"audit.json").read_bytes()).hexdigest() == report["evidence"],
                "Changed evidence")
        needed = {key(i,j) for i in queries for j in range(n) if i != j}
        cache = {} if stage == "stability" else distances
        cache.update(restore(out/stage,report["pairs"],needed-cache.keys(),
                             1024 if stage == "stability" else 512))
        errors = Counter()
        for idx,i in enumerate(queries):
            others = [j for j in range(n) if j != i]
            exact = sorted(others, key=lambda j:cache[key(i,j)])
            require(exact[:10] == audit["reference"][idx], "Wrong reference")
            if stage == "stability":
                for j,pos in zip(audit["original"][idx],audit["new_ranks"][idx],strict=True):
                    require(exact[pos-1] == j, "Incorrect new rank")
                continue
            top = exact[0]
            d = cdist(clouds[i],clouds[top])
            reference = (d.min(0).mean()+d.min(1).mean())/2
            require(abs(reference-cache[key(i,top)]) <= 1e-12,"Chamfer cross-check")
            # Recount only already scored lengths. Never try another confirmation length.
            for size, row in audit["recovered"].items():
                sl = sl_all[i,:int(size)]
                winners = sorted(sl.tolist(),key=lambda j:(cache[key(i,j)],j))[:10]
                require(winners == row["ids"][idx], "Reranking mismatch")
                require(len(set(winners) & set(exact[:10])) == row["hits"][idx],"Recall mismatch")
                if size == length:
                    errors.update(rank for rank,j in enumerate(exact[:10],1) if j not in winners)
        if stage != "stability":
            for size, row in audit["recovered"].items():
                hits = row["hits"]
                result = report["lengths"][size]
                strata = [sum(hits[k:k+16]) for k in range(0,64,16)]
                coverage = sum(h >= 8 for h in hits)
                passing = sum(hits) >= 608 and coverage >= 58 and min(strata) >= 136
                require((sum(hits),coverage,strata,passing) == (result["recovered"],
                       result["coverage"],result["stratum_hits"],result["passed"]), "Gate mismatch")
            diagnostics[stage] = dict(missed_by_rank=dict(errors),
                                     hit_distribution=dict(Counter(audit["recovered"][length]["hits"])))
    require(not (out/"graph.npz").exists() or conf["lengths"][length]["passed"],
            "Graph present after rejection")
    print(json.dumps(diagnostics,sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("panel")
    parser.add_argument("prepared")
    args = parser.parse_args()
    verify(args.root,args.output,args.panel,args.prepared)
