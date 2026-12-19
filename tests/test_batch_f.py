"""Guard the Batch F panel, paired distances and stopping conditions."""

import numpy as np
import pytest

from primrep.geometry.boxes import Box
from primrep.retrieval.geometry import surface
from primrep.retrieval.pool import panel
from primrep.retrieval.panel_f import fresh
from primrep.retrieval.sample_f import sample
from primrep.retrieval.stability_f import grade


def test_panel_excludes_prior_queries():
    counts = {str(i):[3,7,11,17][i%4] for i in range(192)}
    old = dict(panel(counts), counts=counts)
    new = fresh(old)
    assert len(set(new)) == 64
    assert not set(new).intersection(old["calibration"]+old["confirmation"])
    assert [counts[g] for g in new] == [n for n in [3,7,11,17] for _ in range(16)]
    assert fresh(dict(old,counts=dict(reversed(counts.items())))) == new


def test_sobol_prefix_and_geometry():
    box = Box([0,0,0],[1,2,3],[[.6,-.8,0],[.8,.6,0],[0,0,1]])
    for n in (512,1024):
        assert sample([box],n)[0].tobytes() == surface([box],n)[0].tobytes()
    p,c = sample([box],1024)
    q,d = sample([box],2048)
    for x,y in zip(np.split(p,c.cumsum()[:-1]),np.split(q,d.cumsum()[:-1]),strict=True):
        assert np.array_equal(x,y[:len(x)])
    thin = Box([0,0,0],[1e-12,1,1],np.eye(3))
    assert sample([thin],2048)[1].max() == 1024
    assert np.array_equal(sample([thin,box],2048)[0],sample([box,thin],2048)[0])


def test_three_inclusive_gates():
    ranks = np.tile(np.arange(1,11),(16,1))
    ranks[:2,0] = 11
    ranks[2:,9] = 11
    x = np.full((16,10),10.)
    y = x+1
    assert grade(x,y,ranks)["passed"]
    ranks[1,9] = 12
    assert not grade(x,y,ranks)["gates"]["S1"]
    ranks[1,9] = 10
    ranks[2,0],ranks[2,9] = 11,10
    assert not grade(x,y,ranks)["gates"]["S2"]
    assert not grade(x,y+.01,ranks)["gates"]["S3"]


def test_exceptions():
    ranks = np.tile(np.arange(1,11),(16,1))
    x = np.ones((16,10))
    y = x.copy()
    y[2,1] = 0
    assert not grade(x,y,ranks)["passed"]
    y[2,1] = np.inf
    with pytest.raises(ValueError):
        grade(x,y,ranks)
