import numpy as np
import pytest

from primrep.verify_d import mask, verify_order


def test_mask_ignores_absent_geometry():
    for n in (1, 51):
        present = mask(n, 51)
        assert present.tolist() == [True]*n + [False]*(51-n)
        slots = np.zeros((51, 12))
        slots[:n] = 1
        reference = slots[present].copy()
        slots[~present] = 999
        np.testing.assert_array_equal(slots[present], reference)
    with pytest.raises(ValueError):
        mask(52, 51)


def test_missing_or_repeated_leaf():
    with pytest.raises(ValueError):
        verify_order({1:None, 2:None}, [1,1])
