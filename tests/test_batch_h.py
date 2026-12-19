import numpy as np
import pytest
from scipy.spatial.distance import cdist
from primrep.geometry.boxes import Box, PROPER_RELABELINGS
from primrep.retrieval.sample_g import sample
from primrep.retrieval.surface_h import Target, distance

I = np.eye(3)
R = np.array([[.6, -.8, 0], [.8, .6, 0], [0, 0, 1]])
cube = Box([0]*3, [2]*3, I)


def test_known_distances():
    p = np.array([[1,0,0], [1,1,0], [1,1,1], [2,0,0], [2,2,0],
                  [2,2,2], [0,0,0], [.9,0,0], [.2,.7,.4]])
    expected = [0,0,0,1,np.sqrt(2),np.sqrt(3),1,.1,.3]
    for q in PROPER_RELABELINGS:
        t = Target([Box([3,2,1], [2]*3, R @ q)])
        for block in (1, 4, 1024):
            np.testing.assert_allclose(t.distances(p @ R.T + [3,2,1], block),
                                       expected, atol=1e-12, rtol=0)


def test_multiset():
    outer = Box([0]*3, [4]*3, I)
    nearby = Box([1.1,0,0], [2]*3, I)
    thin = Box([8,0,0], [2e-9,2,2], I)
    p = np.array([[0.,0,0], [8,0,0]])
    assert Target([outer,cube]).distances(p)[0] == 1
    for boxes in ([outer,cube,nearby,thin], [thin,nearby,cube,cube,outer]):
        np.testing.assert_allclose(Target(boxes).distances(p), [.1,1e-9], atol=1e-12)
    assert distance(Target([cube]), Target([cube,cube]), sample([cube],512)[0],
                    sample([cube,cube],512)[0], True) == 0


def test_rigid_scale_and_bound():
    b = Box([.1,.2,.3], [2,1,.2], R)
    x,y = (sample([box], 512)[0] for box in (cube,b))
    a,t = Target([cube]), Target([b])
    d = distance(a,t,x,y,True)
    assert d == distance(t,a,y,x,True)
    matrix = cdist(x,y)
    assert d <= (matrix.min(0).mean()+matrix.min(1).mean())/2 + 1e-12
    for q in PROPER_RELABELINGS:
        other = Target([Box(b.center, abs(q).T @ b.lengths, b.frame @ q)])
        np.testing.assert_allclose(other.distances(x), t.distances(x), atol=1e-12, rtol=0)
    for s in (1,3):
        def move(p):
            return s * (p @ R.T) + 2
        aa,bb = (Target([Box(move(v.center), v.lengths*s, R @ v.frame)]) for v in (cube,b))
        assert distance(aa,bb,move(x),move(y),True) == pytest.approx(s*d,abs=1e-12)


def test_invalid():
    with pytest.raises(ValueError):
        Target([])
    for lengths, frame in (([0,1,1], I), ([1]*3, -I), ([np.nan]*3, I)):
        with pytest.raises(ValueError):
            Box([0]*3,lengths,frame)
    with pytest.raises(ValueError):
        Target([cube]).distances(np.full((1,3),np.nan))
