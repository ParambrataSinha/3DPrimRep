"""Batch D checks with artificial boxes and manifest rows."""

from copy import deepcopy

import numpy as np
import pytest

from primrep.batch_d import occupancy, reconcile, save, read_checked, shape
from primrep.census import assign_groups
from primrep.data.canonical import check_limits, encode, LIMITS, Review
from primrep.geometry.boxes import PROPER_RELABELINGS


def raw(r, sides=(2, 2, 3)):
    return dict(center=[1, 2, 3], lengths=list(sides), frame=r.tolist())


@pytest.mark.parametrize("r", [np.eye(3), np.diag([1., 1.+1e-7, 1.]),
    np.array([[1., -1., 0.], [1., 1., 0.], [0., 0., 2**.5]]) / 2**.5,
    np.array([[.6, -.8000001, 0.], [.8, .6, 0.], [0., 0., 1.]])])
def test_all_raw_labellings(r):
    record = raw(r)
    before = deepcopy(record)
    expected = encode(record)
    assert record == before
    assert expected["projected"] == (not np.array_equal(r, np.eye(3)))
    for q in PROPER_RELABELINGS:
        e = encode(raw(r @ q, np.abs(q).T @ record["lengths"]))
        assert e["features"] == expected["features"]
        assert e["rotation"] == expected["rotation"]
        assert e["errors"]["reconstruction"] <= 1e-9


def test_inclusive_limits():
    check_limits(LIMITS)
    for field in LIMITS:
        with pytest.raises(Review):
            check_limits({**LIMITS, field: np.nextafter(LIMITS[field], np.inf)})


@pytest.mark.parametrize("bad", [raw(np.eye(3), (0, 1, 1)), raw(np.diag([1, 1, -1])),
    raw(np.diag([1, 0, 1])), raw(np.diag([1., 1., 1.01])), raw(np.full((3,3), np.nan))])
def test_no_partial_shape(bad):
    inputs = dict(leaves=[dict(instance="one", raw=raw(np.eye(3))), dict(instance="two", raw=bad)])
    with pytest.raises(Review, match="two"):
        shape(inputs)
    assert all("canonical" not in leaf for leaf in inputs["leaves"])


def test_boundary_and_capacity():
    rows = {str(i): dict(category="chair", shape=str(i), sha=str(i), count=n, status="measured",
                         upstream="held" if i == 1 else "train", geometry_key=str(i))
            for i, n in enumerate([3, 15, 4])}
    assign_groups(rows)
    assert reconcile(rows, deepcopy(rows)) == 3
    stats = occupancy(rows, "chair")
    assert stats["K"] == 15 and stats["total"]["empty"] == 23
    assert stats["total"]["occupied"] == [3, 3, 3, 2] + [1]*11
    previous = deepcopy(rows)
    rows["0"]["geometry_key"] = "1"
    with pytest.raises(Review):
        reconcile(rows, previous)


def test_changed_input_and_corruption(tmp_path):
    file = tmp_path / "data.json"
    h = save(file, dict(a=1))
    assert read_checked(file, h) == dict(a=1)
    with pytest.raises(ValueError):
        save(file, dict(a=2))
    file.write_bytes(b"{}")
    with pytest.raises(ValueError):
        read_checked(file, h)
