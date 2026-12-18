import numpy as np
import pytest

from primrep.data.scaling import SharedStats
from primrep.data.synthetic import chair
from primrep.geometry.boxes import canonicalize


def test_t16_group_balance_and_storage():
    # A channel-level algebra fixture, independent of any rotation distribution.
    center = np.arange(12, dtype=float)
    scale = np.arange(1, 13, dtype=float)
    rows = np.stack((center - scale, center + scale))
    stats = SharedStats.fit(rows)
    np.testing.assert_array_equal(stats.mean, center)
    np.testing.assert_array_equal(stats.scale, scale)
    geometry, mask = stats.synthetic_slots(rows, k=4)
    expected = np.array([1 / np.sqrt(3)] * 6 + [1 / np.sqrt(6)] * 6, dtype=np.float32)
    np.testing.assert_array_equal(geometry[0], -expected)
    np.testing.assert_array_equal(geometry[1], expected)
    np.testing.assert_array_equal(mask, [True, True, False, False])
    assert geometry.dtype == np.float32 and mask.dtype == np.bool_
    assert geometry.shape == (4, 12) and not geometry[~mask].any()


def test_t16_training_transform_reused_across_permutations_and_k():
    real = np.stack([canonicalize(b)[0].features() for b in chair(1 / 1024).values()])
    stats = SharedStats.fit(real)
    first, mask = stats.synthetic_slots(real, k=3)
    permutation = [2, 0, 1]
    second, other_mask = stats.synthetic_slots(real[permutation], k=8)
    np.testing.assert_array_equal(first[mask][permutation], second[other_mask])
    assert not second[~other_mask].any()
    assert not first[:, 6:].any()  # All training frames are identical.
    assert stats.mean[0] == 0
    assert stats.scale[0] == np.sqrt(0.5 / 3)
    with pytest.raises(ValueError):
        stats.synthetic_slots(real, k=2)


def test_t16_constant_channels_and_unseen_rows():
    reference = np.full((3, 12), 0.1)
    stats = SharedStats.fit(reference)
    np.testing.assert_array_equal(stats.scale, np.ones(12))
    assert not stats.standardize(reference).any()
    # An unseen value must remain visible. No refit on the query.
    np.testing.assert_array_equal(stats.standardize(reference + 1), np.ones((3, 12)))
    with pytest.raises(ValueError):
        SharedStats.fit(np.empty((0, 12)))
    with pytest.raises(ValueError):
        SharedStats.fit(np.full((1, 12), np.nan))
