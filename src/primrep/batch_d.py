"""Build or verify the private WP02 canonical records. No fitting or model data."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from primrep.census import assign_groups, CATEGORIES
from primrep.data.assembly import digest
from primrep.data.canonical import encode, Review, LIMITS
from primrep.geometry import boxes
from primrep.data import canonical
from primrep.wp02 import record_path, atomic_write


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, data):
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f"Changed evidence: {path.name}")
    else:
        atomic_write(path, payload)
    return sha(path)


def read_checked(path, expected):
    payload = path.read_bytes()
    if sha256(payload).hexdigest() != expected:
        raise ValueError("Artifact digest mismatch")
    return json.loads(gzip.decompress(payload) if path.suffix == ".gz" else payload)


def shape(record):
    encoded = []
    for leaf in record["leaves"]:
        try:
            encoded.append(encode(leaf["raw"]))
        except (Review, np.linalg.LinAlgError) as exc:
            raise Review(f"{leaf['instance']}: {exc}") from exc
    if not encoded:
        raise Review("Empty shape")
    return dict(record, leaves=[dict(r, canonical=e)
                                for r, e in zip(record["leaves"], encoded, strict=True)],
                canonical_key=digest(sorted(e["features"] for e in encoded)))


def occupancy(rows, category):
    selected = [r for r in rows.values() if r["category"] == category]
    k = max(r["count"] for r in selected)
    def stats(records):
        occupied = [sum(r["count"] > j for r in records) for j in range(k)]
        n = len(records)
        leaves = sum(r["count"] for r in records)
        if sum(occupied) != leaves:
            raise ValueError("Slot loss")
        return dict(shapes=n, leaves=leaves, occupied=occupied, empty=k*n-leaves)
    return dict(K=k, total=stats(selected),
                splits={p: stats([r for r in selected if r["partition"] == p])
                        for p in ("training", "validation", "held")})


def reconcile(rows, previous):
    groups = assign_groups(rows)
    changed = [key for key, row in rows.items()
               if any(previous[key][f] != row[f] for f in ("group", "partition"))
               or row["partition"] not in ("training", "validation", "held")]
    if changed:
        raise Review(f"Review changed memberships before freezing: {changed}")
    for members in groups.values():
        if len({rows[k]["partition"] for k in members}) > 1:
            raise Review("Group crossing boundary")
    return len(groups)


def build(src, out, evidence):
    reference = json.loads(evidence.read_text())
    hashes = reference["local_files_sha256"]
    previous = read_checked(src / "provisional.json", hashes["provisional.json"])
    summary = read_checked(src / "structural.json", reference["report_sha256"])
    parity = read_checked(src / "parity.json", hashes["parity.json"])
    if len(previous) != summary["input_rows"] or len(parity["traces"]) != 33:
        raise ValueError("Census mismatch")
    identity = dict(census=sha(evidence), provisional=hashes["provisional.json"],
                    limits=LIMITS, numpy=np.__version__,
                    code={p.name: sha(p) for p in map(Path, (__file__, canonical.__file__,
                                                            boxes.__file__))})
    out.mkdir(exist_ok=True, parents=True)
    if not (out / "inputs.json").exists() and any(out.iterdir()):
        raise ValueError("Missing identity")
    save(out / "inputs.json", identity)
    for c in CATEGORIES:
        (out / c).mkdir(exist_ok=True)
    rows, review, ids = {}, {}, set()
    counts, maxima = Counter(), Counter()
    for key, entry in previous.items():
        raw = read_checked(record_path(src, entry), entry["record_sha256"])
        if (entry["status"] != "measured" or raw["status"] != "measured"
                or raw["source"] != {k: entry[k] for k in raw["source"]}):
            review[key] = "Not measured"
            continue
        try:
            result = shape(raw)
        except Review as exc:
            review[key] = str(exc)
            continue
        leaves = result["leaves"]
        if len(leaves) != entry["count"]:
            raise RuntimeError("Unexpected leaf count")
        for leaf in leaves:
            if leaf["instance"] in ids:
                raise RuntimeError("Repeated instance")
            ids.add(leaf["instance"])
            box = leaf["canonical"]
            counts["projected" if box["projected"] else "intact"] += 1
            # Keep tolerance diagnostics scoped to training chairs.
            if entry["category"] == "chair" and entry["partition"] == "training":
                for metric, value in box["errors"].items():
                    maxima[metric] = max(maxima[metric], value)
        path = record_path(out, entry)
        data = json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        if path.exists():
            if gzip.decompress(path.read_bytes()) != data:
                raise ValueError("Canonical replay mismatch")
        else:
            atomic_write(path, gzip.compress(data, compresslevel=3, mtime=0))
        rows[key] = dict(entry, raw_geometry_key=entry["geometry_key"],
                         geometry_key=result["canonical_key"], canonical_sha256=sha(path))
    if review:
        save(out / "quarantine.json", review)
        raise Review(f"{len(review)} quarantined shapes, see quarantine.json")
    if len(ids) != summary["leaf_instances"] or len(rows) != len(previous):
        raise RuntimeError("Incomplete census")
    group_count = reconcile(rows, previous)
    excluded = sorted({rows["chair/" + s]["group"] for s in parity["traces"]})
    capacities = {c: occupancy(rows, c) for c in CATEGORIES}
    partition = {k: [r["group"], r["partition"]] for k, r in rows.items()}
    index = save(out / "records.json", rows)
    split = save(out / "partitions.json", partition)
    development = save(out / "development.json", excluded)
    freeze = dict(experiment="E-WP02-002", inputs=identity, shapes=len(rows), leaves=len(ids),
                  records=index, partitions=split, groups=group_count, changed_groups=0,
                  quarantine=0, cap_exclusions=0, development=development,
                  development_groups=len(excluded), categories=capacities,
                  frame_counts=dict(counts), chair_training_maxima=dict(maxima))
    print("Dataset SHA-256", save(out / "dataset.json", freeze))
    print(len(rows), len(ids), group_count, counts, dict(maxima))


def load_dataset(root, checksum):
    info = read_checked(root / "dataset.json", checksum)
    rows = read_checked(root / "records.json", info["records"])
    parts = read_checked(root / "partitions.json", info["partitions"])
    if parts != {k: [r["group"], r["partition"]] for k, r in rows.items()}:
        raise ValueError("Partition mismatch")
    return info, rows


def read_shape(root, row):
    record = read_checked(record_path(root, row), row["canonical_sha256"])
    if (record["canonical_key"] != row["geometry_key"] or len(record["leaves"]) != row["count"]
            or record["source"]["sha"] != row["sha"]):
        raise ValueError("Unexpected canonical record")
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("census", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--evidence", type=Path, default=Path("results/E-WP02-001-manifest.json"))
    args = parser.parse_args()
    build(args.census, args.output, args.evidence)
