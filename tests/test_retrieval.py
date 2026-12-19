"""Synthetic WP03 surface, distance, enumeration and pool invariants."""

from copy import deepcopy

import numpy as np
import pytest
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist

from primrep.geometry.boxes import Box
from primrep.retrieval.geometry import surface, descriptor, grid, chamfer, shortlist
from primrep.retrieval.pool import panel, group_members
from primrep.retrieval.prepare import ties


@pytest.mark.parametrize("budget", [512,1024])
def test_sampling(budget):
    box = Box([1.,0.,1.], [2.,3.,4.], [[.6,-.8,0],[.8,.6,0],[0,0,1]])
    small = Box([-1,0,1], [.01,.1,.01], np.eye(3))
    p, counts = surface([box],budget)
    local = (p - box.center) @ box.frame
    assert np.allclose(np.max(np.abs(local)*2/box.lengths, axis=1),1,atol=1e-12,rtol=0)
    assert np.all(np.abs(counts - budget*np.array([12,12,8,8,6,6])/52) < 1)
    repeated, n = surface([box,box,small],budget)
    assert len(n) == 18 and n.sum() == budget and repeated.shape == (budget,3)
    assert np.array_equal(repeated,surface([small,box,box],budget)[0])
    assert np.array_equal(p,surface([box],budget)[0])


def test_chamfer():
    a = cKDTree([[0,0,0],[4,0,0]])
    b = cKDTree([[0,0,0]])
    assert chamfer(a,a) == 0
    assert chamfer(a,b) == chamfer(b,a) == 1
    rng = np.random.default_rng(9)
    x,y = rng.normal(size=(32,3)),rng.normal(size=(33,3))
    d = cdist(x,y)
    assert np.isclose(chamfer(cKDTree(x),cKDTree(y)),(d.min(0).mean()+d.min(1).mean())/2,
                      atol=1e-12,rtol=1e-12)


def test_descriptor_and_search():
    basis = grid(np.zeros(3), np.array([1,2,1]))
    assert basis.shape == (512,3)
    data = np.random.default_rng(42).normal(size=(5,12,3))
    f = np.stack([descriptor(p,basis) for p in data])
    assert np.array_equal(f,np.stack([descriptor(p[::-1],basis) for p in data]))
    f[2] = f[3]
    ids, dist = shortlist(f,2,block=2)
    for i, row in enumerate(ids):
        assert i not in row and np.all(np.diff(dist[i]) >= 0)
        assert list(row) == sorted(set(range(5))-{i}, key=lambda j:(np.linalg.norm(f[i]-f[j]),j))[:3]


def test_panel():
    counts = {str(i):[3,7,11,17][i%4] for i in range(160)}
    p = panel(counts)
    assert panel(dict(reversed(counts.items()))) == p
    assert not set(p["calibration"]) & set(p["confirmation"])
    assert len(p["stability"]) == 16 and set(p["stability"]) <= set(p["calibration"])
    with pytest.raises(ValueError):
        panel({"x":4})


def test_forbidden_and_group_boundary():
    row = dict(group="a",partition="training",category="chair",shape="1",count=5,
               geometry_key="aa",upstream="train")
    rows = {"chair/1":row, "chair/2":dict(row,shape="2",partition="held",group="b"),
            "table/1":dict(row,category="table",group="c")}
    assert group_members(rows) == {"a":["chair/1"]}
    other = deepcopy(rows)
    other["chair/2"]["geometry_key"] = "changed"
    assert group_members(other) == group_members(rows)
    with pytest.raises(ValueError):
        group_members({"chair/1":dict(row,upstream="held")})
    rows["chair/2"]["group"] = "a"
    with pytest.raises(ValueError):
        group_members(rows)


def test_group_and_program_weights():
    data = {g:{k:values for k in ("volume","x","y","z")}
            for g,values in [("a",[0.,.01]),("b",[.011])]}
    r = ties(data,{"a":["1","2"],"b":["3"]})["x"]
    assert r["pooled"]["near"] == r["pooled"]["exact"] == 1
    assert r["programs"]["gaps"] == 5
    assert r["equal_group_mean"]["near"] == .25
