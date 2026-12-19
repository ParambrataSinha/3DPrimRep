"""Exact unordered Chamfer distances in independent, resumable chunks."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import multiprocessing
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.spatial import cKDTree

from primrep.batch_d import save, sha
from primrep.retrieval.geometry import chamfer
from primrep.wp02 import atomic_write


def keys(q, other, n):
    return np.minimum(q, other)*n + np.maximum(q, other)


def _init(path):
    global _trees
    points = np.load(path, mmap_mode="r", allow_pickle=False)
    _trees = [cKDTree(p) for p in points]


def _measure(job):
    offset, pairs = job
    n = len(_trees)
    values = [chamfer(_trees[int(k)//n], _trees[int(k)%n]) for k in pairs]
    return offset, np.asarray(values, dtype="<f8")


def commit(directory, offset, values):
    blob = values.tobytes()
    path = directory / f"{offset}-{sha256(blob).hexdigest()}.bin"
    atomic_write(path, blob)


def cached(directory, offset, count):
    found = list(directory.glob(f"{offset}-*.bin"))
    if not found:
        return None
    if len(found) != 1:
        raise ValueError("Ambiguous chunk")
    path = found[0]
    blob = path.read_bytes()
    if len(blob) != count*8 or sha256(blob).hexdigest() != path.stem.split("-")[1]:
        raise ValueError("Damaged distance chunk")
    return np.frombuffer(blob, dtype="<f8")


class Cache:
    def __init__(self, out, identity, workers):
        self.out, self.workers = out, workers
        save(out/"distance-inputs.json", dict(identity, pairs=sha(Path(__file__))))
        self.keys = np.empty(0, dtype="<i8")
        self.values = np.empty(0, dtype="<f8")

    def measure(self, stage, pairs, budget):
        start = perf_counter()
        unique = np.unique(pairs).astype("<i8")
        missing = np.setdiff1d(unique, self.keys, assume_unique=True)
        path = self.out / stage
        path.mkdir(exist_ok=True)
        plan = dict(count=len(missing), budget=budget, chunk=1024,
                    keys=sha256(missing.tobytes()).hexdigest())
        save(path/"plan.json", plan)
        distances = np.empty(len(missing), dtype="<f8")
        jobs = []
        for offset in range(0, len(missing), plan["chunk"]):
            part = missing[offset:offset+plan["chunk"]]
            existing = cached(path, offset, len(part))
            if existing is None:
                jobs.append((offset,part))
            else:
                distances[offset:offset+len(part)] = existing
        if jobs:
            with ProcessPoolExecutor(max_workers=self.workers, initializer=_init,
                                     initargs=(self.out/f"points{budget}.npy",),
                                     mp_context=multiprocessing.get_context("spawn")) as executor:
                for offset, values in executor.map(_measure, jobs):
                    commit(path, offset, values)
                    distances[offset:offset+len(values)] = values
        if not np.all(np.isfinite(distances)) or np.any(distances < 0):
            raise ValueError("Invalid cached distances")
        joined = np.concatenate([self.keys, missing])
        order = joined.argsort()
        self.keys = joined[order]
        self.values = np.concatenate([self.values,distances])[order]
        measured = sum(len(part) for _,part in jobs)
        print(stage, "measured", measured, "resumed", len(missing)-measured,
              "seconds", round(perf_counter()-start,3), flush=True)
        return dict(directed=pairs.size, unique=len(unique), new=len(missing),
                    reused_from_previous=len(unique)-len(missing),
                    values=sha256(distances.tobytes()).hexdigest())

    def get(self, pairs):
        loc = np.searchsorted(self.keys, pairs)
        if np.any(loc >= len(self.keys)) or not np.array_equal(self.keys[loc],pairs):
            raise ValueError("Missing reference pair")
        return self.values[loc]
