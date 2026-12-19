"""E-WP03-004. Two disjoint Sobol banks with unchanged legacy face prefixes."""

import argparse
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.stats import qmc

from primrep.batch_d import read_checked, read_shape, save, sha
from primrep.retrieval import panel_f
from primrep.retrieval.geometry import _sobol
from primrep.retrieval.prepare import canonical, store_array

PANEL = "29e04d2f04492add98429d70e59f529af57a8040ba11b6f6ecf98db1fdeda0f1"
SAMPLING = "fef49c673fa1e32f4e8573d079ecfa17175ece79ee33fce49d75ea998adfce85"
PARENT = "f0dc88718c1395315a6541a55893c72f07690b8bc97ac1b447861bd6f84e25a5"
WIDTH = 1024
FACES = 512
SEED = 31003


@lru_cache(maxsize=1)
def banks():
    # Keep the historical seed interface. Index by bank, face, then offset.
    points = qmc.Sobol(d=2, scramble=True, seed=SEED).random_base2(20) - 0.5
    table = points.reshape(2, FACES, WIDTH, 2)
    if table[0].tobytes() != _sobol().tobytes():
        raise ValueError("Historical Sobol blocks changed")
    table.flags.writeable = False
    return table


def face_points(counts):
    if (counts.ndim != 1 or not np.issubdtype(counts.dtype, np.integer)
            or not 1 <= len(counts) <= FACES or np.any(counts < 0)
            or np.any(counts > 2 * WIDTH)):
        raise ValueError("Invalid face allocation")
    face = np.repeat(np.arange(len(counts)), counts)
    offset = np.arange(len(face)) - (counts.cumsum() - counts)[face]
    return face, banks()[offset // WIDTH, face, offset % WIDTH]


def sample(boxes, budget):
    if budget not in (512, 1024, 2048, 4096) or not 1 <= len(boxes) <= 51:
        raise ValueError("Unexpected budget or cardinality")
    ordered = sorted(boxes, key=lambda b: tuple(b.features()))
    centres = np.stack([b.center for b in ordered])
    frames = np.stack([b.frame for b in ordered])
    sides = np.stack([b.lengths for b in ordered])
    transverse = np.array([[1, 2], [0, 2], [0, 1]])
    areas = np.repeat(sides[:, transverse].prod(axis=2).ravel(), 2)
    quota = areas / areas.sum() * budget
    counts = np.floor(quota).astype(int)
    spare = budget - counts.sum()
    counts[np.argsort(counts - quota, kind="stable")[:spare]] += 1
    if counts.sum() != budget or counts.max() > budget // 2:
        raise ValueError("Invalid total or opposite-face bound")

    face, uv = face_points(counts)
    box, side = divmod(face, 6)
    axis, sign = divmod(side, 2)
    row = np.arange(budget)
    local = np.empty((budget, 3))
    local[row, axis] = sign - 0.5
    local[row[:, None], transverse[axis]] = uv
    local *= sides[box]
    world = centres[box] + np.einsum("nij,nj->ni", frames[box], local)
    recovered = np.einsum("nji,nj->ni", frames[box], world - centres[box])
    tol = 1e-12 * max(1, np.abs(centres).max(), sides.max())
    if (not np.isfinite(world).all() or np.max(abs(recovered - local)) > tol
            or np.any(abs(recovered) > sides[box] / 2 + tol)):
        raise ValueError("Surface reconstruction failed")
    return world, counts


def inputs(root, old, parent):
    lock, allowed, header = panel_f.inputs(root, old, parent, PANEL)
    previous = read_checked(parent / "sampling.json", SAMPLING)
    verdict = read_checked(parent / "stability.json", PARENT)
    files = previous["files"]
    if (previous["panel"] != PANEL or verdict["inputs"]["sampling"] != SAMPLING
            or sha(parent / "points2048.npy") != files["points2048.npy"]
            or any(files[k] != header["files"][k] for k in ("points512.npy", "points1024.npy"))):
        raise ValueError("Unexpected Batch F inputs")
    return lock, allowed, files, verdict


def prepare(root, old, parent, out):
    lock, allowed, files, _ = inputs(root, old, parent)
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()) and not (out / "identity.json").exists():
        raise ValueError("Use a clean Batch G destination")
    identity = save(out / "identity.json", dict(
        experiment="E-WP03-004", parent=PARENT, panel=PANEL, seed=SEED,
        sampler=sha(Path(__file__)), banks=sha256(banks().tobytes()).hexdigest(),
        baseline=2048, diagnostic=4096, min_hits=144, min_local=46, max_relative=0.10))
    prior = {n: np.load((parent if n == 2048 else old) / f"points{n}.npy",
                        mmap_mode="r", allow_pickle=False) for n in (512, 1024, 2048)}
    clouds = np.empty((len(lock["members"]), 4096, 3))
    total = empty = largest = extended_faces = 0
    usage = []
    for i, members in enumerate(lock["members"].values()):
        boxes = list(canonical(read_shape(root, allowed[members[0]])).values())
        for n, expected in prior.items():
            if sample(boxes, n)[0].tobytes() != expected[i].tobytes():
                raise ValueError(f"Historical cloud mismatch at row {i}, budget {n}")
        cloud, counts = sample(boxes, 4096)
        if cloud.tobytes() != sample(boxes[::-1], 4096)[0].tobytes():
            raise ValueError("Permutation changed sampling")
        clouds[i] = cloud
        total += len(counts)
        empty += int((counts == 0).sum())
        largest = max(largest, int(counts.max()))
        extended_faces += int((counts > WIDTH).sum())
        usage.append(int(np.maximum(counts - WIDTH, 0).sum()))

    files["points4096.npy"] = store_array(out / "points4096.npy", clouds)
    report = dict(identity=identity, files=files, faces=total, empty_faces=empty,
                  largest_allocation=largest, groups=len(usage), extended_faces=extended_faces,
                  extended_groups=sum(x > 0 for x in usage), extension_points=sum(usage),
                  usage=save(out / "usage.json", usage))
    print(save(out / "sampling.json", report), report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "old", "parent", "out"):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))
