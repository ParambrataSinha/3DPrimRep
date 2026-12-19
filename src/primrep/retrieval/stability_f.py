"""Paired sampling diagnostics. Ranks always refer to exhaustive search."""

import argparse
from pathlib import Path

import numpy as np

from primrep.batch_d import save, sha, read_checked
from primrep.retrieval import sample_f, panel_f
from primrep.retrieval.gate import exhaust, rank
from primrep.retrieval.pairs import Cache
from primrep.retrieval.verify import restore


def distribution(values):
    if not values.size:
        return None
    return dict(zip(("median","p95","maximum"), np.percentile(values,[50,95,100],
                                                           method="linear").tolist()))


def grade(before, after, ranks):
    if (any(a.shape != (16,10) for a in (before,after,ranks))
            or not np.isfinite(before).all() or not np.isfinite(after).all()
            or np.any(before < 0) or np.any(after < 0)
            or not np.issubdtype(ranks.dtype, np.integer) or np.any(ranks < 1)
            or np.any(np.diff(np.sort(ranks,axis=1), axis=1) == 0)):
        raise ValueError("Malformed distance or rank panel")
    def summary(x,y,positions):
        valid = (x > 0) & (y > 0)
        signed = y-x
        return dict(hits=int((positions <= 10).sum()), local=int((positions[:,:3] <= 10).sum()),
                    first_retained=int((positions[:,0] == 1).sum()),
                    unchanged=int((positions == np.arange(1,11)).sum()),
                    beyond_twenty=int((positions > 20).sum()), worst_rank=int(positions.max()),
                    valid_pairs=int(valid.sum()), zero_transitions=int(((x==0) != (y==0)).sum()),
                    median_signed=float(np.median(signed)), absolute=distribution(abs(signed)),
                    relative=distribution(abs(signed[valid])/x[valid]))
    overall = summary(before,after,ranks)
    groups = [summary(before[i:i+4],after[i:i+4],ranks[i:i+4]) for i in range(0,16,4)]
    gates = dict(S1=overall["hits"] >= 144, S2=overall["local"] >= 46,
                 S3=bool(overall["relative"] and overall["relative"]["median"] <= .10),
                 zero_review=overall["zero_transitions"] == 0)
    return dict(overall=overall, strata=groups, gates=gates, passed=all(gates.values()))


def original(old, q, n):
    # Reuse the archived 1,024-point exhaustive evidence, never the 512 rankings.
    stats = read_checked(old/"stability.json",panel_f.OLD_STABILITY)
    evidence = read_checked(old/"stability"/"audit.json",stats["evidence"])
    if evidence["query"] != q.tolist():
        raise ValueError("Changed stability panel")
    pair = lambda i,j: min(i,j)*n + max(i,j)
    required = {pair(i,j) for i in q.tolist() for j in range(n) if j != i}
    saved = restore(old/"stability",stats["pairs"],required,1024)
    candidates = np.array([[j for j in range(n) if j != i] for i in q.tolist()])
    cd = np.array([[saved[pair(i,j)] for j in ids] for i,ids in zip(q,candidates,strict=True)])
    neighbours, before, boundary = rank(candidates,cd)
    if neighbours.tolist() != evidence["reference"]:
        raise ValueError("Original ranking mismatch")
    return neighbours,before,boundary,cd


def run(root, old, out, panel, sampling, workers):
    lock,_,header = panel_f.inputs(root,old,out,panel)
    sample = read_checked(out/"sampling.json",sampling)
    if (sample["panel"] != panel or sample["sampler"] != sha(Path(sample_f.__file__))
            or sample["files"]["points2048.npy"] != sha(out/"points2048.npy")
            or any(sample["files"][name] != header["files"][name]
                   for name in ("points512.npy","points1024.npy"))):
        raise ValueError("Cloud identity mismatch")
    identity = dict(panel=panel,sampling=sampling,grade=sha(Path(__file__)),
                    pool=sha(Path(panel_f.__file__)),experiment="E-WP03-003")
    ids = list(lock["members"])
    q = np.array([ids.index(g) for g in lock["stability"]])
    n = len(ids)
    prior,before,old_ties,old_cd = original(old,q,n)
    cache = Cache(out,identity,workers)
    high,_,ties,pairs,others,cd = exhaust(q,n,cache,"stability",2048)
    positions = np.argsort(cd,axis=1,kind="stable").argsort(axis=1)+1
    columns = prior - (prior > q[:,None])
    if not np.array_equal(np.take_along_axis(others,columns,axis=1),prior):
        raise ValueError("Mismatched pair")
    after = np.take_along_axis(cd,columns,axis=1)
    ranks = np.take_along_axis(positions,columns,axis=1)
    result = grade(before,after,ranks)
    transitions = np.argwhere((old_cd==0) != (cd==0))
    exceptions = [[int(q[i]),int(others[i,j])] for i,j in transitions]
    if exceptions:
        result["gates"]["zero_review"] = False
        result["passed"] = False
    evidence = dict(query=q.tolist(),original=prior.tolist(),reference=high.tolist(),
                    before=before.tolist(),after=after.tolist(),new_ranks=ranks.tolist(),
                    zero_transitions=exceptions)
    result.update(inputs=identity, pairs=pairs, all_zero_transitions=len(exceptions),
                  boundary=[int(old_ties.sum()),int(ties.sum())],
                  audit=save(out/"stability"/"audit.json",evidence))
    print(save(out/"stability.json",result),result["gates"],result["overall"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("old",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("panel")
    parser.add_argument("sampling")
    parser.add_argument("--workers",type=int,default=4)
    args = parser.parse_args()
    run(args.root,args.old,args.out,args.panel,args.sampling,args.workers)
