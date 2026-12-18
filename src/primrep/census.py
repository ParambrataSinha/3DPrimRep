"""Reconcile WP02 local records and publish only aggregate, pre-decision evidence."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from primrep.data.assembly import digest
from primrep.wp02 import CATEGORIES, atomic_write, load_record, record_path


SPLIT_SEED = "3dprimrep-sprint0-split-v1"
EDGES = (1e-8, 1e-6, 1e-4, 1e-2)


def assign_groups(rows):
    """Join exact program and geometry identities transitively before assigning groups."""
    parent = {key: key for key in rows}

    def find(key):
        while key != parent[key]:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    owners = {}
    for key, row in rows.items():
        for field in ("sha", "geometry_key"):
            if not row[field]:
                continue
            other = owners.setdefault((field, row[field]), key)
            a, b = find(key), find(other)
            parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for key in sorted(rows):
        groups[find(key)].append(key)
    for members in groups.values():
        categories = {rows[k]["category"] for k in members}
        if len(categories) != 1:
            raise ValueError("Cross-category identity conflict requires review")
        category = categories.pop()
        group = digest(members)
        held = any(rows[k]["upstream"] == "held" for k in members)
        bucket = int(digest([SPLIT_SEED, category, group]), 16)
        internal = "validation" if bucket * 10 < 2**256 else "training"
        for k in members:
            row = rows[k]
            if row["status"] != "measured":
                partition = "review"
            elif row["upstream"] == "held":
                partition = "held"
            elif held:
                partition = "boundary_quarantine"
            else:
                partition = internal
            row.update(group=group, partition=partition)
    return groups


def histogram(values):
    return dict(sorted(Counter(values).items()))


def describe(values):
    if not values:
        return None
    return dict(zip(("min", "median", "p95", "p99", "max"),
                    np.percentile(values, [0, 50, 95, 99, 100]).tolist()))


def training_diagnostics(out, rows):
    """No access to frames outside the internal training partition of chairs."""
    values = defaultdict(list)
    bands = [0] * 5
    shapes = [0] * 5
    selected = []
    for key, row in rows.items():
        if row["category"] != "chair" or row["partition"] != "training":
            continue
        if row["upstream"] != "train" or row["status"] != "measured":
            raise ValueError("Training diagnostic boundary violation")
        selected.append(key)
        source = {k: row[k] for k in ("category", "shape", "upstream", "sha")}
        record = load_record(record_path(out, source), source)
        encountered = set()
        for leaf in record["leaves"]:
            metrics = leaf["diagnostics"]
            for name, value in metrics.items():
                if name != "status":
                    values[name].append(value)
            band = int(np.searchsorted(EDGES, metrics["orth"], side="left"))
            bands[band] += 1
            encountered.add(band)
        for band in encountered:
            shapes[band] += 1
    return dict(pool_sha256=digest(sorted(selected)), shapes=len(selected), leaves=sum(bands),
                upper_inclusive=list(EDGES), leaf_bands=bands, shapes_touching_band=shapes,
                diagnostics={name: describe(v) for name, v in values.items()})


def category_stats(rows):
    counts = [r["count"] for r in rows if r["count"]]
    split_counts = {}
    for part in sorted({r["partition"] for r in rows}):
        group = [r["count"] for r in rows if r["partition"] == part]
        split_counts[part] = dict(shapes=len(group), leaf_max=max(group), leaves=sum(group))
    sizes = Counter(r["group"] for r in rows)
    return dict(
        source=histogram(r["upstream"] for r in rows),
        statuses=histogram(r["status"] for r in rows), emitted=sum(counts),
        leaf_histogram=histogram(counts), leaf_stats=describe(counts),
        above_12=sum(n > 12 for n in counts), depth_histogram=histogram(r["depth"] for r in rows),
        reflect_chains=sum(r["reflect"] for r in rows),
        translate_chains=sum(r["translate"] for r in rows),
        shapes_with_reflection=sum(r["reflect"] > 0 for r in rows),
        shapes_with_translation=sum(r["translate"] > 0 for r in rows),
        exact_programs=len({r["sha"] for r in rows if r["sha"]}),
        raw_geometries=len({r["geometry_key"] for r in rows if r["geometry_key"]}),
        groups=len(sizes), repeated_groups=sum(n > 1 for n in sizes.values()),
        group_size_histogram=histogram(sizes.values()), proposed_partitions=split_counts)


def summarize(out):
    identity = json.loads((out / "inputs.json").read_text())
    sources = json.loads((out / "inventory.json").read_text())
    check = json.loads((out / "parity.json").read_text())
    if digest(sources) != identity["inventory"] or check["identity"] != digest(identity):
        raise ValueError("Inventory or parity gate mismatch")
    expected = {record_path(out, src) for src in sources}
    if len(expected) != len(sources) or expected != set(out.glob("*/*.json.gz")):
        raise ValueError("Missing, repeated or unexpected source record")
    rows, seen, parity, dtypes = {}, set(), set(), set()
    for src in sources:
        path = record_path(out, src)
        record = load_record(path, src)
        leaves = record.get("leaves", [])
        shape, category = src["shape"], src["category"]
        key = category + "/" + shape
        rows[key] = dict(**src, status=record["status"], count=len(leaves),
                         geometry_key=record.get("geometry_key"), depth=0, reflect=0, translate=0,
                         record_sha256=sha256(path.read_bytes()).hexdigest())
        if category == "chair" and shape in check["traces"]:
            raw = [{k: v for k, v in leaf.items() if k != "diagnostics"} for leaf in leaves]
            if digest(raw) != check["traces"][shape]:
                raise ValueError("Production differs from parity trace")
            parity.add(shape)
        if sorted(r["declaration_index"] for r in leaves) != list(range(len(leaves))):
            raise ValueError("Invalid declaration permutation")
        for i, leaf in enumerate(leaves):
            if leaf["executor_index"] != i or leaf["instance"] in seen:
                raise ValueError("Invalid traversal or duplicate instance")
            seen.add(leaf["instance"])
            dtypes.add(leaf["raw"]["dtype"])
            if not leaf["diagnostics"]["status"]:
                raise ValueError("Missing geometry diagnostics")
            chain = leaf["path"]
            rows[key]["depth"] = max(rows[key]["depth"], len(chain))
            operations = {op["operation"] for step in chain for op in step["operations"]}
            for op in operations:
                rows[key][op] += 1
    if len(parity) != 33:
        raise ValueError("Missing production controls")
    groups = assign_groups(rows)
    for members in groups.values():
        parts = {rows[k]["partition"] for k in members} - {"review", "boundary_quarantine"}
        if len(parts) > 1:
            raise ValueError("Duplicate leakage")
    manifest = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    report = dict(
        experiment="E-WP02-001", stage="structural only, no final eligibility or cap",
        inputs=identity, split_seed=SPLIT_SEED, raw_dtypes=sorted(dtypes),
        manifest_sha256=sha256(manifest).hexdigest(), controls_reproduced=len(parity),
        compressed_record_bytes=sum(p.stat().st_size for p in expected),
        leaf_instances=len(seen), input_rows=len(rows),
        categories={c: category_stats([r for r in rows.values() if r["category"] == c])
                    for c in CATEGORIES},
        chair_training_only=training_diagnostics(out, rows))
    return manifest, report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest, report = summarize(args.output)
    for name, payload in [("provisional.json", manifest),
                          ("structural.json", json.dumps(report, indent=2, allow_nan=False).encode())]:
        path = args.output / name
        if path.exists() and path.read_bytes() != payload:
            raise ValueError(f"Unexpected change to {name}. Preserve prior evidence for review.")
        if not path.exists():
            atomic_write(path, payload)
    print(json.dumps(report, indent=2))
