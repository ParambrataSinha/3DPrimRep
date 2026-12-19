"""Batch K measurements on directed edges and valid slots."""
from dataclasses import asdict

import numpy as np

from primrep.predictors.consistency import slot_consistency
from primrep.retrieval.cache_i import check_values

BLOCKS = ("center", "lengths", "rotation", "presence")


def components(a, b):
    """Rows are packed clean slots. Mask first, then sum float64 squares."""
    both = (a[..., 12] == 1) & (b[..., 12] == 1)
    sq = (a - b)**2
    g = np.where(both[..., None], sq[..., :12], 0).sum(-2)
    return np.stack([g[..., :3].sum(-1), g[..., 3:6].sum(-1),
                     g[..., 6:].sum(-1), sq[..., 12].sum(-1)], -1), sq.sum((-2, -1))


def summary(x):
    median, p95 = np.percentile(x, [50, 95], method="linear")
    return dict(min=float(x.min()), median=float(median), p95=float(p95), max=float(x.max()))


def p1(x, ids, ps, scales):
    check_values(ps, np.maximum(scales[:, None], scales[ids]))
    counts = x[..., 12].sum(1).astype(int)
    gap = abs(counts[:, None] - counts[ids])
    blocks = np.empty((*ids.shape, 4))
    full = np.empty_like(ps, dtype=float)
    for start in range(0, len(ids), 128):
        s = slice(start, start + 128)
        blocks[s], full[s] = components(x[s, None], x[ids[s]])
    if not np.array_equal(blocks[..., -1], gap):
        raise ValueError("Non-prefix presence")
    primary = np.sqrt(blocks.sum(-1)) / ps
    padded = np.sqrt(full) / ps

    def report(mask):
        support = mask.sum(1)
        return dict(edges=int(mask.sum()), queries=int((support > 0).sum()),
                    queries_by_edge_count=np.bincount(support, minlength=ids.shape[1]+1).tolist(),
                    ratio=summary(primary[mask]) if mask.any() else None,
                    squared={key: dict(summary(v[mask]), sum=float(v[mask].sum()))
                             for key, v in zip(BLOCKS, blocks.transpose(2, 0, 1))} if mask.any() else {})

    strata = {str(i): gap == i for i in range(4)}
    strata.update({"4-6": (gap >= 4) & (gap <= 6), "7+": gap >= 7})
    return dict(all=report(gap >= 0), strata={k: report(v) for k, v in strata.items()},
                padded=summary(padded), undefined=0), (blocks, primary, padded)


def p3(x):
    result = slot_consistency(x[..., :12], x[..., 12] == 1)
    report = asdict(result)
    for key in ("overall", *BLOCKS[:3]):
        report[key]["score"] = getattr(result, key).score
    return report


def ranks(scores, higher=False):
    return [dict(value=v, rules=sorted(k for k, s in scores.items() if s == v))
            for v in sorted(set(scores.values()) - {None}, reverse=higher)]
