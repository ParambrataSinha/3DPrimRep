"""E-WP03-003. Extend the sealed Sobol allocation without changing Batch E."""

import argparse
from pathlib import Path

import numpy as np

from primrep.batch_d import read_shape, save, sha
from primrep.retrieval.geometry import _sobol
from primrep.retrieval.panel_f import inputs
from primrep.retrieval.prepare import canonical, store_array


def sample(boxes, budget):
    if budget not in (512, 1024, 2048) or not 1 <= len(boxes) <= 51:
        raise ValueError("Unsupported budget or cardinality")
    ordered = sorted(boxes, key=lambda b: tuple(b.features()))
    c = np.stack([b.center for b in ordered])
    r = np.stack([b.frame for b in ordered])
    sides = np.stack([b.lengths for b in ordered])
    other = np.array([[1, 2], [0, 2], [0, 1]])
    area = np.repeat(sides[:, other].prod(axis=2).ravel(), 2)
    quota = area / area.sum() * budget
    count = np.floor(quota).astype(int)
    spare = budget - count.sum()
    count[np.argsort(count-quota, kind="stable")[:spare]] += 1
    # Each face has an equal opposite face. Even a thin slab fits the old block.
    if count.max() > _sobol().shape[1] or count.sum() != budget:
        raise ValueError("Face allocation overflow")
    face = np.repeat(np.arange(len(count)), count)
    index, normal = divmod(face, 6)
    axis, sign = divmod(normal, 2)
    row = np.arange(budget)
    offset = row - (count.cumsum() - count)[face]
    local = np.empty((budget, 3))
    local[row, axis] = sign - .5
    local[row[:, None], other[axis]] = _sobol()[face, offset]
    local *= sides[index]
    world = c[index] + np.einsum("nij,nj->ni", r[index], local)
    back = np.einsum("nji,nj->ni", r[index], world - c[index])
    tol = 1e-12 * max(1, np.abs(c).max(), sides.max())
    if (not np.isfinite(world).all() or np.max(abs(back-local)) > tol
            or np.any(abs(back) > sides[index]/2 + tol)):
        raise ValueError("Surface reconstruction failed")
    return world, count


def prepare(root, old, out, checksum):
    lock, allowed, header = inputs(root, old, out, checksum)
    parents = {n: np.load(old/f"points{n}.npy", mmap_mode="r", allow_pickle=False)
               for n in (512,1024)}
    clouds = np.empty((len(lock["members"]), 2048, 3))
    total, empty, largest = 0, 0, 0
    for idx, members in enumerate(lock["members"].values()):
        boxes = list(canonical(read_shape(root, allowed[members[0]])).values())
        for n, previous in parents.items():
            if sample(boxes,n)[0].tobytes() != previous[idx].tobytes():
                raise ValueError(f"Changed {n}-point cloud at row {idx}")
        cloud, counts = sample(boxes,2048)
        if cloud.tobytes() != sample(boxes[::-1],2048)[0].tobytes():
            raise ValueError("Order-dependent sampling")
        clouds[idx] = cloud
        total += len(counts)
        empty += int((counts == 0).sum())
        largest = max(largest,int(counts.max()))
    files = {k:v for k,v in header["files"].items() if k.startswith("points")}
    files["points2048.npy"] = store_array(out/"points2048.npy", clouds)
    return dict(panel=checksum, files=files, sampler=sha(Path(__file__)), groups=len(clouds),
                faces=total, empty_faces=empty, largest_allocation=largest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("old", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("panel")
    args = parser.parse_args()
    report = prepare(args.root,args.old,args.out,args.panel)
    print(save(args.out/"sampling.json",report),report)
