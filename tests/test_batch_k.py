import itertools

import numpy as np
import pytest

from primrep.data.chairs import cells, fit, hilbert, orders, pack, presence, reference_loss
from primrep.geometry.boxes import Box
from primrep.predictors.chairs import components, p1, p3, ranks
from primrep.predictors.distortion import distortion
from primrep.retrieval.pool import group_members


def test_hilbert():
    path = sorted(itertools.product(range(2), repeat=3), key=lambda p: hilbert(p, 1))
    assert ["".join(map(str, p)) for p in path] == ["000","001","011","010","110","111","101","100"]
    for bits in (2, 3):
        points = list(itertools.product(range(2**bits), repeat=3))
        indices = [hilbert(p, bits) for p in points]
        assert sorted(indices) == list(range(len(points)))
        ordered = np.array(points)[np.argsort(indices)]
        assert (abs(np.diff(ordered, axis=0)).sum(1) == 1).all()
    assert hilbert([1023, 0, 0]) == 2**30-1
    np.testing.assert_array_equal(cells(np.array([[0., .5, 1], [1/1024, -1, 2]]),
                                        [[0,.25,0], [1,.75,1]]), [[0,512,1023],[1,0,1023]])


def test_ordering():
    boxes = {i: Box(c, [s, 1, 1], np.eye(3)) for i, c, s in
             [(4, [1, 0, 0], 2), (3, [0, 0, 1], 1), (2, [0, 0, 1], 1)]}
    bounds = [[-5000]*3, [5000]*3]
    ids, views = orders(boxes, "g", bounds)
    assert views["height"].ids == views["hilbert"].ids == (2, 3, 4)
    assert views["volume"].ids == (4, 2, 3)
    assert views == orders(dict(reversed(boxes.items())), "g", bounds)[1]
    for view in views.values():
        assert sorted(view.ids) == sorted(ids)
        np.testing.assert_array_equal(view.features(boxes)[np.argsort(view.ids)],
                                      [boxes[i].features() for i in sorted(ids)])


def test_fit_pack():
    rows = np.full((3, 12), .1)
    rows[:, 0] = [-1., 0, 1.]
    stats, _ = fit(rows)
    assert (stats.scale[1:] == 1).all()
    x = pack(stats, rows)
    np.testing.assert_allclose(x[:3, 0], [-1/np.sqrt(2), 0, 1/np.sqrt(2)])
    assert not x[3:].any() and not x[:, 1:12].any() and x[1, 12] == 1
    np.testing.assert_array_equal(pack(fit(rows[::-1])[0], rows[::-1])[:3], x[2::-1])
    with pytest.raises(ValueError):
        pack(stats, np.tile(rows, (18, 1)))
    rows[0, 1] += 1e-8
    with pytest.raises(ValueError, match="floor"):
        fit(rows)


def test_presence_and_loss():
    x = np.zeros((2, 51, 13))
    x[0, [0, 2], 12] = .5
    keep, audit = presence(x)
    assert audit["holes"].tolist() == [1, 0] and audit["empty"].tolist() == [False, True]
    errors = np.ones_like(x)
    errors[0, 1, :12] = 2
    np.testing.assert_allclose(reference_loss(errors, keep), [2, 1])
    np.testing.assert_allclose(reference_loss(errors, keep, True), [2+3/51, 2])


def test_cardinality():
    x = np.zeros((3, 13))
    x[:2, 12] = 1
    x[:2, 0] = [1, 3]
    y = x.copy()
    y[2, [0, 12]] = [5, 1]
    blocks, full = components(x, y)
    assert blocks.tolist() == [0, 0, 0, 1] and full == 26
    z = y[[2, 0, 1]]
    assert components(x, z)[0].tolist() == [20, 0, 0, 1]
    a = z.copy()
    a[2] = 0
    assert np.sqrt(components(a, x)[0].sum()) == distortion(a[:2,:12], x[:2,:12], 1).ratio
    x[2, 1] = 99
    assert components(x, a)[0].sum() == 20
    ids = np.array([[1], [0]])
    for d in (0., 1e-13, np.nan):
        with pytest.raises(ValueError):
            p1(np.stack([a, y]), ids, np.full((2, 1), d), np.ones(2))


def test_support_and_ties():
    x = np.zeros((2, 3, 13))
    x[:, 0, 12] = x[0, 1, 12] = 1
    x[0, 1, 0] = 2
    scores = p3(x)
    assert scores["low_support"] == (1, 2)
    assert scores["overall"]["score"] == 1 and scores["rotation"]["score"] is None
    assert ranks(dict(b=1, a=1, c=None)) == [dict(value=1, rules=["a","b"])]


def test_duplicate_leak():
    row = dict(category="chair", partition="training", group="a", upstream="train", shape="1", count=3)
    with pytest.raises(ValueError, match="leakage"):
        group_members({"chair/1": row, "chair/2": dict(row, partition="test")})
