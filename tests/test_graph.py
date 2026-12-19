"""Graph fixtures use synthetic clouds and no protected geometry."""

import numpy as np
import pytest
from scipy.spatial import cKDTree

from primrep.retrieval.geometry import descriptor, grid, chamfer, shortlist
from primrep.retrieval.graph import edges
from primrep.retrieval.pairs import Cache, keys


def test_graph_geometry_invariance_and_zero_edges():
    p = np.random.default_rng(9).normal(size=(15,16,3))
    p[0] = p[1]
    basis = grid(np.zeros(3),np.ones(3))
    def build(data):
        f = np.stack([descriptor(a,basis) for a in data])
        ids,ds = shortlist(f,12,block=4)
        trees = list(map(cKDTree,data))
        cd = np.array([[chamfer(trees[i],trees[j]) for j in row] for i,row in enumerate(ids)])
        return edges(ids,ds,cd,np.arange(3,18))
    a,b = build(p),build(p[:,::-1])
    assert a["chamfer"][0,0] == 0
    assert a["neighbours"][0,0] == 1
    for key in a:
        if key in ("chamfer", "descriptor"):
            np.testing.assert_allclose(a[key],b[key],rtol=1e-12,atol=1e-12)
        else:
            np.testing.assert_array_equal(a[key],b[key])
    with pytest.raises(ValueError):
        edges(np.tile(np.arange(11),(15,1)),np.zeros((15,11)),np.zeros((15,11)),a["count"])


def test_restart_and_reuse(tmp_path):
    p = np.random.default_rng(7).normal(size=(8,32,3))
    np.save(tmp_path/"points512.npy",p)
    ids = keys(np.array([0,1,2]), np.array([1,0,4]), 8)
    for run in range(2):
        cache = Cache(tmp_path,{"case":"test"},1)
        counts = cache.measure("panel",ids,512)
        assert counts["new"] == 2
        d = cache.get(ids)
        assert d[0] == d[1] and d[0] > 0
        assert cache.measure("reuse",ids,512)["new"] == 0
        if run:
            np.testing.assert_array_equal(d,previous)
        previous = d

def test_confirmation_failure_blocks_production(tmp_path):
    from primrep.batch_d import save
    from primrep.retrieval.graph import produce
    cal = dict(inputs={},selected=256,calibration=dict(lengths={"256":dict(passed=True)}))
    save(tmp_path/"calibration.json",cal)
    save(tmp_path/"confirmation.json",dict(lengths={"256":dict(passed=False)}))
    with pytest.raises(ValueError,match="blocked"):
        produce(tmp_path,{},None,256,{})
    assert not (tmp_path/"graph.npz").exists()
