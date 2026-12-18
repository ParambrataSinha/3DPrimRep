"""Pinned ShapeAssembly census. Never alter the programs or write model inputs."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import platform
import subprocess
import time

import numpy as np

from primrep.data import assembly, diagnostics
from primrep.data.assembly import REVISION, digest, geometry, load_executor, observe
from primrep.data.diagnostics import inspect_leaves


CATEGORIES = ("chair", "table", "storage")
PARITY_SEED = "3dprimrep-parity-v1"


def inventory(root):
    def git(*args):
        return subprocess.check_output(["git", "-C", root, *args], text=True).strip()

    paths = ["code/ShapeAssembly.py", "code/data_splits", "code/data"]
    if git("rev-parse", "HEAD") != REVISION or git("status", "--porcelain", "--", *paths):
        raise ValueError("Use a clean checkout of the pinned ShapeAssembly inputs")
    sources = []
    for category in CATEGORIES:
        def split(name):
            path = root / "code/data_splits" / category / (name + ".txt")
            ids = path.read_text().split()
            if len(ids) != len(set(ids)):
                raise ValueError("Repeated split ID")
            return set(ids)

        train, held = split("train"), split("val")
        if train & held:
            raise ValueError("Overlapping upstream IDs")
        files = {p.stem: p for p in (root / "code/data" / category).glob("*.txt")}
        for shape in sorted(train | held | set(files)):
            if not shape.isdecimal():
                raise ValueError("Unexpected shape ID")
            partition = "train" if shape in train else "held" if shape in held else "unlisted"
            checksum = sha256(files[shape].read_bytes()).hexdigest() if shape in files else None
            sources.append(dict(category=category, shape=shape, upstream=partition, sha=checksum))
    return sources


def read_program(root, src):
    file = root / "code/data" / src["category"] / (src["shape"] + ".txt")
    data = file.read_bytes()
    if sha256(data).hexdigest() != src["sha"]:
        raise ValueError("Program has changed since inventory")
    return data.decode().splitlines(keepends=True)


def parity(sa, root, sources):
    train = {s["shape"]: s for s in sources if s["category"] == "chair"
             and s["upstream"] == "train" and s["sha"]}
    sample = ["173"] + sorted(set(train) - {"173"}, key=lambda i: digest([PARITY_SEED, i]))[:32]
    if len(sample) != 33:
        raise ValueError("Incomplete control sample")
    results = {}
    for shape in sample:
        lines = read_program(root, train[shape])
        native = sa.hier_execute(sa.make_hier_prog(lines), return_cubes=True)
        rows = observe(sa, sa.make_hier_prog(lines), "chair", shape)
        if [geometry(c) for c in native] != [r["raw"] for r in rows]:
            raise RuntimeError(f"Geometry mismatch in parity fixture {shape}")
        if shape == "173":
            indices = [r["executor_index"] for r in sorted(rows, key=lambda r: r["declaration_index"])]
            if indices != [2, 4, 3, 5, 0, 1]:
                raise RuntimeError("Unexpected order for chair 173")
        results[shape] = digest(rows)
    return results


def atomic_write(path, payload):
    part = path.with_suffix(path.suffix + ".part")
    part.write_bytes(payload)
    part.replace(path)


def record_path(out, src):
    return out / src["category"] / (src["shape"] + ".json.gz")


def load_record(path, source):
    record = json.loads(gzip.decompress(path.read_bytes()))
    if record["source"] != source:
        raise ValueError("Record source differs from inventory")
    return record


def extract(sa, lines, src):
    result = {"source": src}
    stage = "parse"
    try:
        hierarchy = sa.make_hier_prog(lines)
        result.update(root=hierarchy["name"], root_bbox=hierarchy["prog"][0])
        stage = "execution"
        rows = observe(sa, hierarchy, src["category"], src["shape"])
        stage = "diagnostics"
        status, key = inspect_leaves(rows)
        result.update(leaves=rows, status=status, geometry_key=key)
    except Exception as exc:
        result.update(status=stage + "_failure", error_type=type(exc).__name__, error=str(exc))
    return result


def process_one(sa, root, out, src):
    file = record_path(out, src)
    if file.exists():
        return "reused", load_record(file, src)["status"]
    if not src["sha"] or src["upstream"] == "unlisted":
        result = dict(source=src, status="missing" if not src["sha"] else "unlisted")
    else:
        result = extract(sa, read_program(root, src), src)
    payload = json.dumps(result, separators=(",", ":"), allow_nan=False).encode()
    atomic_write(file, gzip.compress(payload, compresslevel=3, mtime=0))
    return "written", result["status"]


def _init(root, out):
    global _runtime
    _runtime = load_executor(root), root, out


def _worker(src):
    return process_one(*_runtime, src)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "run"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    start = time.monotonic()
    root, out = args.source.resolve(), args.output.resolve()
    sources = inventory(root)
    sa = load_executor(root)
    identity = dict(upstream=REVISION, inventory=digest(sources),
                    python=platform.python_version(), platform=platform.platform(),
                    numpy=np.__version__, torch=sa.torch.__version__, faiss=sa.faiss.__version__,
                    default_dtype=str(sa.torch.get_default_dtype()),
                    code={Path(f).name: sha256(Path(f).read_bytes()).hexdigest()
                          for f in (__file__, assembly.__file__, diagnostics.__file__)})
    out.mkdir(parents=True, exist_ok=True)
    header = out / "inputs.json"
    if header.exists() and json.loads(header.read_bytes()) != identity:
        raise ValueError("Mismatched run identity. Use a separate output directory.")
    if not header.exists():
        if any(out.iterdir()):
            raise ValueError("Nonempty directory without run identity")
        atomic_write(header, json.dumps(identity, indent=2).encode())
        atomic_write(out / "inventory.json", json.dumps(sources).encode())
    check = out / "parity.json"
    if args.action == "check":
        matches = parity(sa, root, sources)
        atomic_write(check, json.dumps(dict(identity=digest(identity), traces=matches)).encode())
        print(f"{len(sources)} inventory rows, {len(matches)} exact controls")
        return
    gate = json.loads(check.read_bytes())
    if gate["identity"] != digest(identity) or len(gate["traces"]) != 33:
        raise ValueError("Missing parity check")
    for category in CATEGORIES:
        (out / category).mkdir(exist_ok=True)
    totals = {"written": 0, "reused": 0}
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("spawn"),
                             initializer=_init, initargs=(root, out)) as pool:
        results = pool.map(_worker, sources, chunksize=20)
        for index, (action, status) in enumerate(results, 1):
            totals[action] += 1
            totals[status] = totals.get(status, 0) + 1
            if index % 1000 == 0 or index == len(sources):
                print(index, totals, round(time.monotonic() - start, 2), "seconds", flush=True)
                if index == 1000 and totals.get("execution_failure", 0) == index:
                    raise RuntimeError("Systematic execution failure")


if __name__ == "__main__":
    main()
