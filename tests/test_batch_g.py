"""Batch G integrity, using synthetic geometry and the public seed only."""

import numpy as np
import pytest
from scipy.stats import qmc

from primrep.geometry.boxes import Box
from primrep.retrieval.sample_f import sample as legacy
from primrep.retrieval.sample_g import face_points, sample


def test_all_bank_indices():
    raw = qmc.Sobol(d=2, scramble=True, seed=31003).random_base2(20) - 0.5
    face, uv = face_points(np.full(512, 2048))
    assert np.array_equal(face, np.arange(2**20) // 2048)
    paired = uv.reshape(512, 2048, 2)
    for f in range(512):
        start = f * 1024
        assert np.array_equal(paired[f, :1024], raw[start:start + 1024])
        start += 524288
        assert np.array_equal(paired[f, 1024:], raw[start:start + 1024])


def test_crossing_after_empty_face():
    _, first = face_points(np.array([0, 1024]))
    face, extended = face_points(np.array([0, 1025, 1]))
    assert np.array_equal(first, extended[:1024])
    assert face[1023:].tolist() == [1, 1, 2]
    with pytest.raises(ValueError):
        face_points(np.array([2049]))


def test_slab_at_limit():
    slab = Box([0, 0, 0], [1e-12, 1, 1], np.eye(3))
    points, counts = sample([slab], 4096)
    assert counts.tolist() == [2048, 2048, 0, 0, 0, 0]
    assert np.all(points[:2048, 0] == -5e-13)
    assert np.all(points[2048:, 0] == 5e-13)
    assert np.all(abs(points[:, 1:]) <= 0.5)
    assert len(np.unique(points[:, 1:], axis=0)) == 4096


def test_duplicates_and_legacy_bytes():
    box = Box([1, 2, 3], [1, 2, 3], [[.6, -.8, 0], [.8, .6, 0], [0, 0, 1]])
    tiny = Box([-1, 3, 2], [1e-4, 1e-4, 1e-4], np.eye(3))
    boxes = [box, box, tiny]
    for n in (512, 1024, 2048, 4096):
        cloud, counts = sample(boxes, n)
        assert len(counts) == 18 and counts.sum() == len(cloud) == n
        assert np.all(counts[6:] > 0)
        assert cloud.tobytes() == sample(boxes[::-1], n)[0].tobytes()
        if n < 4096:
            assert cloud.tobytes() == legacy(boxes, n)[0].tobytes()
    with pytest.raises(ValueError):
        sample(boxes, 8192)

def test_extension_edges_count_either_endpoint_once():
    from primrep.retrieval.stability_g import diagnostics

    x = np.ones((2, 2))
    y = np.array([[1., .8], [.9, .5]])
    neighbours = np.array([[1, 2], [0, 2]])
    ranks = np.array([[1, 12], [3, 1]])
    for usage, count in [([1, 0, 0], 3), ([0, 0, 0], 0), ([1, 1, 1], 4)]:
        result = diagnostics(x, y, ranks, np.array([0, 1]), neighbours, usage)
        assert result["extended"]["edges"] == count
        assert result["original_only"]["edges"] == 4 - count
        assert (result["extended"]["relative"] is None) == (count == 0)
        assert len(result["query"]) == 2

def test_dense_both_directions_across_blocks():
    from primrep.retrieval.verify_g import dense

    source = np.zeros((257, 3))
    source[-1, 0] = 2
    target = np.array([[0, 0, 0], [5, 0, 0]])
    expected = (2 / 257 + 3 / 2) / 2
    assert dense(source, target) == pytest.approx(expected, abs=1e-12)
    assert dense(target, source) == pytest.approx(expected, abs=1e-12)
