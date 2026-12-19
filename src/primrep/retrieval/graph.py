"""Persist one directed graph after both D011 panels pass."""

from collections import Counter
import io
import json
from pathlib import Path

import numpy as np

from primrep.batch_d import save, sha
from primrep.retrieval.gate import rank
from primrep.retrieval.pairs import keys
from primrep.wp02 import atomic_write


def edges(shortlist, descriptor_distances, chamfers, counts):
    n = len(counts)
    q = np.arange(n)[:, None]
    if (shortlist.shape != chamfers.shape or descriptor_distances.shape != shortlist.shape
            or np.any(shortlist == q) or np.any(shortlist < 0) or np.any(shortlist >= n)
            or np.any(np.diff(np.sort(shortlist, axis=1),axis=1) == 0)):
        raise ValueError("Invalid shortlist membership")
    ids, cd, boundary = rank(shortlist, chamfers)
    selected = np.empty_like(cd)
    for i, row in enumerate(shortlist):
        lookup = dict(zip(row, descriptor_distances[i], strict=True))
        selected[i] = [lookup[j] for j in ids[i]]
    if (np.any(np.diff(cd,axis=1) < 0) or np.any(cd < 0) or not np.isfinite(selected).all()
            or np.any(selected < 0)):
        raise ValueError("Invalid distance")
    return dict(neighbours=ids, chamfer=cd, descriptor=selected,
                rank=np.arange(1,11), count=counts, neighbour_count=counts[ids],
                boundary_tie=boundary)


def produce(out, lock, cache, length, identity):
    cal = json.loads((out/"calibration.json").read_bytes())
    conf = json.loads((out/"confirmation.json").read_bytes())
    if (cal["inputs"] != identity or cal["selected"] != length
            or not cal["calibration"]["lengths"][str(length)]["passed"]
            or not conf["lengths"][str(length)]["passed"]):
        raise ValueError("Graph blocked by retrieval gate")
    sl = np.load(out/"shortlist.npy",allow_pickle=False)
    sd = np.load(out/"distances.npy",allow_pickle=False)
    group_ids = np.array(list(lock["members"]))
    counts = np.array([lock["counts"][g] for g in group_ids])
    n = len(counts)
    candidates = sl[:,:length]
    pending = keys(np.arange(n)[:,None],candidates,n)
    cost = cache.measure("production",pending,512)
    data = edges(candidates,sd[:,:length],cache.get(pending),counts)
    delta = np.abs(counts[:,None]-data["neighbour_count"])
    histogram = dict(sorted(Counter(delta.ravel().tolist()).items()))
    stream = io.BytesIO()
    np.savez(stream, group_ids=group_ids, panel=identity["panel"], prepared=identity["prepared"],
             **data)
    path = out/"graph.npz"
    if path.exists() and path.read_bytes() != stream.getvalue():
        raise ValueError("Graph replay mismatch")
    if not path.exists():
        atomic_write(path,stream.getvalue())
    report = dict(inputs=identity, graph=sha(path), code=sha(Path(__file__)),
                  length=length, k=10, edges=int(delta.size), groups=n, pairs=cost,
                  cardinality_differences=histogram, zero=int((data["chamfer"]==0).sum()),
                  descriptor_boundary=int((sd[:,length-1] == sd[:,length]).sum()),
                  chamfer_boundary=int(data["boundary_tie"].sum()))
    print(save(out/"production.json",report),report)
