"""Build ordering-independent cloud and shortlist caches from a sealed panel."""

import argparse
from collections import Counter
import io
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
import scipy

from primrep.batch_d import read_shape, save, sha, read_checked
from primrep.geometry.boxes import Box
from primrep.orderings import scalar_order
from primrep.predictors.distortion import synthetic_ties
from primrep.retrieval import geometry, pool
from primrep.wp02 import atomic_write


def store_array(path, array):
    stream = io.BytesIO()
    np.save(stream, array, allow_pickle=False)
    payload = stream.getvalue()
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError("Array changed: " + path.name)
    else:
        atomic_write(path, payload)
    return sha(path)


def profile(lock_hash):
    return dict(panel=lock_hash, python=platform.python_version(), numpy=np.__version__,
                scipy=scipy.__version__, code={p.name:sha(p) for p in
                 map(Path, (__file__, geometry.__file__, pool.__file__))})


def read_features(out, panel_hash, expected_header):
    header = read_checked(out/"prepared.json", expected_header)
    if header["inputs"] != profile(panel_hash):
        raise ValueError("Wrong cache profile")
    for file, expected in header["files"].items():
        if sha(out/file) != expected:
            raise ValueError("Corrupt cache: " + file)
    return header


def canonical(record):
    leaves = record["leaves"]
    boxes = {}
    for leaf in leaves:
        c = leaf["canonical"]
        boxes[int(leaf["instance"], 16)] = Box(c["features"][:3], c["features"][3:6],
                                                c["rotation"])
    if len(boxes) != len(leaves):
        raise ValueError("Lost leaf")
    return boxes


def ties(data, members):
    report = {}
    for rule in ("volume", "x", "y", "z"):
        totals, programs = Counter(), Counter()
        fractions = []
        for group, rules in data.items():
            gaps = rules[rule]
            exact = sum(x == 0 for x in gaps)
            near = sum(0 < x <= .01 for x in gaps)
            frequencies = dict(gaps=len(gaps), exact=exact, near=near,
                               any_exact=int(exact > 0), any_near=int(near > 0))
            totals.update(frequencies)
            programs.update({k:n*len(members[group]) for k,n in frequencies.items()})
            fractions.append([exact/len(gaps), near/len(gaps)])
        report[rule] = dict(groups=len(data), pooled=dict(totals), programs=dict(programs),
                            equal_group_mean=dict(zip(("exact","near"), np.mean(fractions,axis=0))))
    return report


def prepare(root, out, panel_hash, reference):
    start = perf_counter()
    lock, allowed = pool.checked(root, out, panel_hash)
    inputs = profile(panel_hash)
    save(out/"inputs.json", inputs)
    members = lock["members"]
    clouds = {b: np.empty((len(members), b, 3)) for b in (512,1024)}
    gaps, unsampled = {}, Counter()
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for idx, (group, keys) in enumerate(members.items()):
        boxes = canonical(read_shape(root, allowed[keys[0]]))
        geometry_rows = sorted(tuple(b.features()) for b in boxes.values())
        for key in keys[1:]:
            copies = canonical(read_shape(root, allowed[key]))
            if geometry_rows != sorted(tuple(b.features()) for b in copies.values()):
                raise ValueError("Group has distinct features")
        values = list(boxes.values())
        corners = np.vstack([b.corners() for b in values])
        lo, hi = np.minimum(lo, corners.min(0)), np.maximum(hi, corners.max(0))
        for budget in clouds:
            points, counts = geometry.surface(values, budget)
            if not np.array_equal(geometry.surface(values[::-1], budget)[0], points):
                raise ValueError("Sampling depends on leaf order")
            clouds[budget][idx] = points
            unsampled[str(budget)] += int((counts == 0).sum())
        gaps[group] = {r: synthetic_ties(scalar_order(boxes,r),boxes).gaps
                       for r in ("volume","x","y","z")}
    summary = ties(gaps, members)
    original = reference["checks"]["chair_training"]
    for rule, r in summary.items():
        p = r["programs"]
        if (p["gaps"] != original["adjacent_gaps"]
                or p["exact"] != original["exact"][rule]["tied_gaps"]
                or p["any_exact"] != original["exact"][rule]["shapes_with_ties"]):
            raise ValueError("WP02 continuity failed")
    files = {"gaps.json":save(out/"gaps.json", gaps)}
    for budget, points in clouds.items():
        name = f"points{budget}.npy"
        files[name] = store_array(out/name, points)
    sampled = perf_counter()
    basis = geometry.grid(lo, hi)
    features = np.stack([geometry.descriptor(p, basis) for p in clouds[512]])
    described = perf_counter()
    ids, distances = geometry.shortlist(features)
    searched = perf_counter()
    for name, a in (("basis",basis),("features", features),("shortlist",ids),
                    ("distances", distances)):
        files[name+".npy"] = store_array(out/(name+".npy"), a)
    header = dict(inputs=inputs, files=files, ties=summary, unsampled_faces=dict(unsampled),
                  bounds=[lo.tolist(), hi.tolist()])
    print("prepared", save(out/"prepared.json", header))
    print("sampling, descriptor, shortlist seconds", sampled-start, described-sampled,
          searched-described)


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("panel")
    args = parser.parse_args()
    reference = json.loads(Path("results/E-WP02-002-canonical.json").read_bytes())
    prepare(args.root, args.output, args.panel, reference)
