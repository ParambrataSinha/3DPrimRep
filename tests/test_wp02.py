"""CPU-only when SHAPEASSEMBLY_ROOT points to the pinned checkout."""

import os
from pathlib import Path

import numpy as np
import pytest

from primrep.data.assembly import geometry, load_executor, observe
from primrep.data.diagnostics import inspect_leaves
from primrep.wp02 import load_record, process_one


@pytest.fixture(scope="module")
def sa():
    if not os.getenv("SHAPEASSEMBLY_ROOT"):
        pytest.skip("Set SHAPEASSEMBLY_ROOT to run upstream parity fixtures")
    return load_executor(Path(os.environ["SHAPEASSEMBLY_ROOT"]))


def nested():
    return """Assembly Program_0 {
    bbox = Cuboid(1, 1, 1, True)
    Program_1 = Cuboid(0.4, 0.4, 0.4, True)
    cube1 = Cuboid(0.2, 0.2, 0.2, True)
    attach(Program_1, bbox, 0.5, 0.5, 0.5, 0.25, 0.5, 0.5)
    attach(cube1, bbox, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
    reflect(Program_1, X)
}
Assembly Program_1 {
    bbox = Cuboid(0.4, 0.4, 0.4, True)
    cube0 = Cuboid(0.02, 0.1, 0.1, True)
    attach(cube0, bbox, 0.5, 0.5, 0.5, 0.1, 0.5, 0.5)
    translate(cube0, X, 6, 0.6)
}
""".replace("    ", "\t").splitlines(True)


def test_nested_translation_and_reflection(sa):
    def trace():
        return observe(sa, sa.make_hier_prog(nested()), "fixture", "1")

    rows = trace()
    assert rows == trace()
    native = sa.hier_execute(sa.make_hier_prog(nested()), return_cubes=True)
    assert [r["raw"] for r in rows] == [geometry(c) for c in native]
    assert len(rows) == len({r["instance"] for r in rows}) == 15
    ordered = sorted(rows, key=lambda r: r["declaration_index"])
    assert ordered[-1]["executor_index"] == 0
    for start in (0, 7):
        for i, row in enumerate(ordered[start:start + 7]):
            ancestor, leaf = row["path"]
            assert ancestor["declaration"] == "Program_1" and leaf["declaration"] == "cube0"
            assert bool(ancestor["operations"]) == bool(start)
            if start:
                assert ancestor["operations"][0]["operation"] == "reflect"
            assert leaf["source"] == ordered[start]["instance"]
            if i:
                assert leaf["operations"][0]["copy"] == i
                assert leaf["operations"][0]["operation"] == "translate"


@pytest.mark.parametrize("copies", [1, 11])
def test_depth_first_and_count(sa, copies):
    lines = [line.replace("X, 6,", f"X, {copies},") for line in nested()
             if "reflect(" not in line]
    rows = observe(sa, sa.make_hier_prog(lines), "fixture", "2")
    assert len(rows) == copies + 2
    assert [r["declaration_index"] for r in rows] == [copies + 1, *range(copies + 1)]
    assert [len(r["path"]) for r in rows] == [1] + [2] * (copies + 1)


def test_173_resume(sa, tmp_path):
    from hashlib import sha256
    root = Path(os.environ["SHAPEASSEMBLY_ROOT"])
    src = dict(category="chair", shape="173", upstream="train",
               sha=sha256((root / "code/data/chair/173.txt").read_bytes()).hexdigest())
    (tmp_path / "chair").mkdir()
    assert process_one(sa, root, tmp_path, src)[0] == "written"
    rows = load_record(tmp_path / "chair/173.json.gz", src)["leaves"]
    assert [r["executor_index"] for r in sorted(rows, key=lambda r: r["declaration_index"])] == [
        2, 4, 3, 5, 0, 1]
    assert [[step["declaration"] for step in r["path"]] for r in rows] == [
        ["cube1"], ["cube2"], ["Program_1", "cube0"], ["Program_1", "cube1"],
        ["Program_1", "cube0"], ["Program_1", "cube1"]]
    assert process_one(None, root, tmp_path, src)[0] == "reused"
    with pytest.raises(ValueError):
        process_one(None, root, tmp_path, {**src, "sha": "wrong"})
    (tmp_path / "chair/173.json.gz").write_bytes(b"truncated")
    with pytest.raises(OSError):
        process_one(None, root, tmp_path, src)


def test_no_silent_repair():
    for matrix, status in [(np.eye(3), "measured"), (np.diag([1, 1, -1]), "negative"),
                           (np.diag([1, 1, 0]), "invalid"), (np.full((3, 3), np.nan), "invalid")]:
        rows = [{"raw": dict(center=[0]*3, lengths=[1]*3, frame=matrix.tolist())}]
        assert inspect_leaves(rows)[0] == status
        if np.isfinite(matrix).all():
            np.testing.assert_array_equal(rows[0]["raw"]["frame"], matrix)
