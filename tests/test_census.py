"""Boundary checks use artificial records only."""

import numpy as np
import pytest

from primrep.census import assign_groups, training_diagnostics
from primrep.data.diagnostics import inspect_leaves, raw_key
from primrep.geometry.boxes import PROPER_RELABELINGS


def source(key, program, geometry, upstream="train"):
    return dict(category="chair", shape=key, sha=program, geometry_key=geometry,
                upstream=upstream, status="measured")


def test_transitive_group_and_boundary():
    rows = {"a": source("a", "program1", "g1"), "b": source("b", "program1", "g2"),
            "c": source("c", "program3", "g2", "held")}
    assign_groups(rows)
    assert len({r["group"] for r in rows.values()}) == 1
    assert [rows[i]["partition"] for i in "abc"] == [
        "boundary_quarantine", "boundary_quarantine", "held"]


def test_stable_grouping_and_quarantine():
    rows = {"a": source("a", "program1", "g1"), "b": source("b", "program2", "g1"),
            "c": source("c", "program3", "g2")}
    rows["c"]["status"] = "invalid"
    reversed_rows = {k: v.copy() for k, v in reversed(rows.items())}
    assign_groups(rows)
    assign_groups(reversed_rows)
    assert rows == reversed_rows
    assert rows["a"]["partition"] == rows["b"]["partition"]
    assert rows["c"]["partition"] == "review"


def test_only_training_chairs_read_by_diagnostics(tmp_path):
    # No records exist for these other populations. Opening even one would fail.
    rows = {c + p: dict(category=c, partition=p)
            for c in ("chair", "table", "storage")
            for p in ("validation", "held", "review", "boundary_quarantine", "training")
            if (c, p) != ("chair", "training")}
    assert training_diagnostics(tmp_path, rows)["leaves"] == 0
    rows["bad"] = dict(category="chair", partition="training", upstream="held")
    with pytest.raises(ValueError, match="boundary"):
        training_diagnostics(tmp_path, rows)


def test_signed_axis_identity_preserves_multiplicity():
    lengths = np.array([2.0, 3.0, 4.0])
    def key(q):
        return raw_key(dict(center=[0, 0, 1], lengths=(np.abs(q).T @ lengths).tolist(),
                            frame=q.tolist()))
    original = key(np.eye(3))
    for q in PROPER_RELABELINGS:
        assert key(q) == original
    raw = dict(center=[0, 0, 1], lengths=lengths.tolist(), frame=np.eye(3).tolist())
    single = inspect_leaves([dict(raw=raw)])
    double = inspect_leaves([dict(raw=raw), dict(raw=raw)])
    assert single[0] == double[0] == "measured"
    assert single[1] != double[1]
