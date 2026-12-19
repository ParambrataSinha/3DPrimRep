"""PS-only cache for the locked Batch I chair pool."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import multiprocessing
from pathlib import Path
from time import perf_counter

import numpy as np

from primrep.batch_d import read_checked, read_shape, save, sha
from primrep.retrieval import sample_g, surface_h
from primrep.retrieval.pairs import cached, commit, keys
from primrep.retrieval.prepare import canonical
from primrep.retrieval.verify import require

H_MANIFEST = "477a0453e62ab79caafd0407c8c9603106c49d96c8256462a5ffbc6f01a3facc"


def initialize(targets, path):
    global state
    state = targets, np.load(path, mmap_mode="r", allow_pickle=False)


def evaluate(part):
    targets, cloud = state
    n = len(targets)
    return np.array([surface_h.distance(targets[i], targets[j], cloud[i], cloud[j])
                     for i, j in zip(part // n, part % n)], dtype="<f8")


def check_values(values, scale):
    require(np.isfinite(values).all() and np.all(values > 1e-12 * scale),
            "Distinct-group zero, near-zero or invalid PS distance. Stop for review.")


class Pool:
    def __init__(self, root, old, parent, surface, out):
        lock, allowed, files, _ = sample_g.inputs(root, old, parent)
        self.lock = lock
        self.groups = list(lock["members"])
        self.n = len(self.groups)
        self.targets = [surface_h.Target(canonical(read_shape(root, allowed[m[0]])).values())
                        for m in lock["members"].values()]
        self.scales = np.array([t.scale for t in self.targets])
        self.path = parent / "points2048.npy"
        self.cloud = np.load(self.path, mmap_mode="r", allow_pickle=False)
        self.out = out
        self.old = old
        manifest = read_checked(Path("results/E-WP03-005-manifest.json"), H_MANIFEST)
        for name, digest in manifest["private_sha256"].items():
            require(sha(surface / name) == digest, "Batch H artifact mismatch")
        source = Path(surface_h.__file__)
        require(sha(source) == manifest["inputs_sha256"]["src/primrep/retrieval/surface_h.py"],
                "PS kernel changed")
        plan = read_checked(surface / "ps/plan.json", manifest["private_sha256"]["ps/plan.json"])
        self.ids = np.array(plan["pairs"])
        q = self.queries("stability")
        expected = np.unique(keys(q[:, None], self.others(q), self.n))
        require(np.array_equal(expected, self.ids), "Wrong historical pairs")
        self.values = np.concatenate([cached(surface / "ps", i, 2*len(self.ids[i:i+256]))[::2]
                                      for i in range(0, len(self.ids), 256)])
        self.check(self.ids, self.values)
        self.identity = dict(experiment="E-WP03-006", panel=sample_g.PANEL, prior=H_MANIFEST,
                             split=lock["split"], dataset=lock["dataset"], estimator="PS2048",
                             cloud=files["points2048.npy"], grid="analytic8", ladder=[256,384,512],
                             source={p.name: sha(p) for p in source.parent.glob("*.py") if p.name != "verify_i.py"})

    def queries(self, panel):
        return np.array([self.groups.index(g) for g in self.lock[panel]])

    def others(self, q):
        a = np.broadcast_to(np.arange(self.n), (len(q), self.n))
        return a[a != q[:, None]].reshape(len(q), -1)

    def check(self, ids, values):
        check_values(values, np.maximum(self.scales[ids // self.n], self.scales[ids % self.n]))

    def oracle(self, q, neighbours, values):
        for i, row, data in zip(q, neighbours, values, strict=True):
            for j, value in zip(row, data, strict=True):
                a, b = self.targets[i], self.targets[j]
                ref = (a.rectangles(self.cloud[j]).mean() + b.rectangles(self.cloud[i]).mean()) / 2
                require(abs(ref-value) <= 1e-12 * max(a.scale, b.scale), "PS rectangle audit")

    def measure(self, stage, q, candidates, seal, restore=False):
        requested = keys(q[:, None], candidates, self.n)
        unique = np.unique(requested)
        missing = np.setdiff1d(unique, self.ids, assume_unique=True)
        folder = self.out / stage
        plan = dict(seal=seal, count=len(missing), chunk=512,
                    keys=sha256(missing.astype("<i8").tobytes()).hexdigest())
        if restore:
            require((folder / "plan.json").is_file(), "Missing plan")
        folder.mkdir(exist_ok=True)
        save(folder / "plan.json", plan)
        start = perf_counter()
        values = np.zeros(len(missing))
        jobs = []
        for i in range(0, len(missing), 512):
            part = missing[i:i+512]
            row = cached(folder, i, len(part))
            if row is None:
                jobs.append((i, part))
            else:
                values[i:i+len(part)] = row
        if jobs:
            require(not restore, "Incomplete frozen cache")
            with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn"),
                                     initializer=initialize, initargs=(self.targets,self.path)) as pool:
                for (i, part), row in zip(jobs, pool.map(evaluate, (p for _,p in jobs)), strict=True):
                    commit(folder, i, row)
                    self.check(part, row)
                    values[i:i+len(row)] = row
        self.check(missing, values)
        elapsed = perf_counter() - start
        measured = sum(len(p) for _, p in jobs)
        print(stage, "new", measured, "seconds", elapsed, flush=True)
        combined = np.concatenate([self.ids, missing])
        order = combined.argsort()
        self.ids = combined[order]
        self.values = np.concatenate([self.values, values])[order]
        stats = dict(directed=requested.size, unique=len(unique), added=len(missing),
                     digest=sha256(values.tobytes()).hexdigest())
        return self.values[np.searchsorted(self.ids, requested)], stats, elapsed, measured
