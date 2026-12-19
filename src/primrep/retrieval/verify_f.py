"""Recount sealed Batch F distances without constructing another query panel."""

import argparse
from pathlib import Path
from statistics import median

import numpy as np
from scipy.spatial.distance import cdist

from primrep.batch_d import read_checked, sha
from primrep.retrieval import panel_f
from primrep.retrieval.verify import require, restore


def verify(root, old, out, panel, sampling, verdict):
    lock, _, _ = panel_f.inputs(root,old,out,panel)
    groups = sorted(lock["counts"])
    require(len(set(lock["confirmation"])) == 64, "Repeated confirmation query")
    original = read_checked(old/"queries.json",panel_f.PREVIOUS)
    excluded = set(original["calibration"]+original["confirmation"])
    require(not excluded.intersection(lock["confirmation"]), "Spent confirmation group")
    sample = read_checked(out/"sampling.json",sampling)
    require(sample["panel"] == panel, "Sampling panel")
    require(sample["files"]["points2048.npy"] == sha(out/"points2048.npy"), "Changed samples")
    result = read_checked(out/"stability.json",verdict)
    require(result["inputs"]["sampling"] == sampling, "Sampling hash")
    audit = read_checked(out/"stability"/"audit.json", result["audit"])
    q = [groups.index(g) for g in lock["stability"]]
    require(q == audit["query"], "Query mismatch")
    n = len(groups)
    def key(i,j):
        return min(i,j)*n+max(i,j)
    needed = {key(i,j) for i in q for j in range(n) if j != i}
    previous = read_checked(old/"stability.json",panel_f.OLD_STABILITY)
    low = restore(old/"stability",previous["pairs"],needed,1024)
    high = restore(out/"stability",result["pairs"],needed,2048)
    clouds = np.load(out/"points2048.npy",mmap_mode="r",allow_pickle=False)
    archived = np.load(old/"points1024.npy",mmap_mode="r",allow_pickle=False)
    hit, local, changes = [], [], []
    for row,i in enumerate(q):
        others = [j for j in range(n) if j != i]
        before = sorted(others,key=lambda j: low[key(i,j)])[:10]
        after = sorted(others,key=lambda j: high[key(i,j)])
        require(before == audit["original"][row] and after[:10] == audit["reference"][row],
                "Neighbour mismatch")
        hit.append(len(set(before).intersection(after[:10])))
        local.append(len(set(before[:3]).intersection(after[:10])))
        for col,j in enumerate(before):
            a,b = low[key(i,j)],high[key(i,j)]
            require(a == audit["before"][row][col] and b == audit["after"][row][col]
                    and after.index(j)+1 == audit["new_ranks"][row][col], "Distance mismatch")
            if a > 0 and b > 0:
                changes.append(abs(a-b)/a)
            for points,expected in ((archived,a),(clouds,b)):
                d = cdist(points[i],points[j])
                require(abs((d.min(0).mean()+d.min(1).mean())/2-expected) <= 1e-12,
                        "Dense reference disagrees")
                del d
    transitions = sum((low[k]==0) != (high[k]==0) for k in needed)
    change = median(changes) if changes else None
    gates = dict(S1=sum(hit)>=144,S2=sum(local)>=46,S3=change is not None and change<=.1,
                 zero_review=transitions==0)
    require(result["gates"] == gates and result["passed"] == all(gates.values()), "Gate error")
    require(result["overall"]["hits"] == sum(hit) and result["overall"]["local"] == sum(local),
            "Numerator mismatch")
    if changes:
        require(result["overall"]["relative"]["median"] == change, "Median mismatch")
    if not result["passed"]:
        for name in ("shortlist.npy","features.npy","calibration","confirmation",
                     "production","graph.npz"):
            require(not (out/name).exists(), "Unexpected downstream output")
    print("Top ten", hit, "Top three", local, "Median", change, gates)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root","old","out"):
        parser.add_argument(name,type=Path)
    for name in ("panel","sampling","verdict"):
        parser.add_argument(name)
    verify(**vars(parser.parse_args()))
