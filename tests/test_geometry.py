import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from primrep.data.synthetic import chair
from primrep.geometry.boxes import Box, PROPER_RELABELINGS, canonicalize, corner_error


@pytest.mark.parametrize("lengths", [(2, 3, 5), (2, 2, 5), (2, 2, 2)])
def test_t04_all_relabellings(lengths, record_property):
    frame = Rotation.from_rotvec([1.2, -0.35, 2.7]).as_matrix()
    original = Box([0.75, 2, -0.125], lengths, frame)
    target, _ = canonicalize(original)
    assert len({tuple(q.flat) for q in PROPER_RELABELINGS}) == 24
    worst = 0.0
    for q in PROPER_RELABELINGS:
        # Construct the same box by reindexing axes, independently of the encoder.
        indices = np.argmax(np.abs(q), axis=0)
        equivalent = Box(original.center, original.lengths[indices], frame @ q)
        result, transform = canonicalize(equivalent)
        np.testing.assert_array_equal(result.features(), target.features())
        np.testing.assert_array_equal(result.frame, equivalent.frame @ transform)
        np.testing.assert_array_equal(canonicalize(result)[0].features(), target.features())
        assert np.trace(result.frame) >= np.trace(equivalent.frame)
        # Rebuild all three axes using just the 12 geometric channels.
        x = result.features()
        assert x.shape == (12,)
        u, v = x[6:9], x[9:12]
        decoded = Box(x[:3], x[3:6], np.column_stack((u, v, np.cross(u, v))))
        worst = max(worst, corner_error(original, decoded) / max(lengths))
    record_property("max_relative_corner_error", worst)
    assert worst <= 1e-9


def test_t04_exact_orientation_tie():
    c = np.sqrt(0.5)
    # ±45 degrees around z are equally close. The negative x-y entry wins.
    expected = np.array([[c, -c, 0], [c, c, 0], [0, 0, 1]])
    original = Box([0, 0, 0], [1, 2, 3], expected)
    for q in PROPER_RELABELINGS:
        other = Box(original.center, np.abs(q).T @ original.lengths, expected @ q)
        np.testing.assert_array_equal(canonicalize(other)[0].features(), original.features())


def test_t04_reject_malformed_without_repair():
    for frame in (np.diag([1, 1, -1]), np.diag([1, 1, 2]), np.zeros((3, 3))):
        with pytest.raises(ValueError):
            Box([0, 0, 0], [1, 2, 3], frame)
    for bad in (0, -1, np.nan, np.inf):
        with pytest.raises(ValueError):
            Box([0, 0, 0], [1, 2, bad], np.eye(3))


def test_t03_geometry_only():
    reference = chair(0)
    for delta in (-1 / 1024, 0, 1 / 1024):
        parts = chair(delta)
        assert set(parts) == {"seat", "left", "right"}
        np.testing.assert_array_equal(parts["seat"].features(), reference["seat"].features())
        for label, sign in (("left", 1), ("right", -1)):
            leg = parts[label]
            np.testing.assert_array_equal(leg.center, reference[label].center)
            assert np.prod(leg.lengths) == 1 / 16 + sign * delta
            assert leg.corners()[:, 1].max() == parts["seat"].corners()[:, 1].min()
    with pytest.raises(ValueError):
        chair(1 / 16)
