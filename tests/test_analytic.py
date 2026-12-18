from fractions import Fraction

import numpy as np
import pytest
from scipy.integrate import quad

from primrep.predictors.analytic import (
    gaussian_iv,
    integrated_gaussian_iv,
    two_atom_velocity,
    wall_slope,
)


def test_t01_pointwise_variance(record_property):
    # At the midpoint the likelihoods agree, so the velocities are equiprobable.
    velocities = [Fraction(x) / (1 - Fraction(1, 2)) for x in (-1, 1)]
    expected = sum(v**2 for v in velocities) / 2
    assert expected == 4
    mean, variance = two_atom_velocity(state=0, time=0.5, gap=2)
    record_property("variance", variance)
    assert abs(mean) <= 1e-10
    assert abs(variance - float(expected)) <= 1e-10


@pytest.mark.parametrize("gap,expected", [(1, 30575), (2, 122450)])
def test_t02_atomic_wall(gap, expected, record_property):
    time = 0.98
    # The finite differences evaluate the posterior, not the derivative formula.
    steps = 1e-5 / 2.0 ** np.arange(5)
    slopes = []
    for h in steps:
        above = two_atom_velocity(h, time, gap)[0]
        below = two_atom_velocity(-h, time, gap)[0]
        slopes.append((above - below) / (2 * h))
    errors = np.abs(np.array(slopes) / expected - 1)
    record_property("last_slope", float(slopes[-1]))
    record_property("relative_errors", errors.tolist())
    assert abs(wall_slope(time, gap) / expected - 1) <= 1e-5
    assert (np.diff(errors) < 0).all()
    assert errors[-1] <= 1e-5


@pytest.mark.parametrize("spectrum", [(1,), (0.25, 1, 4), (0, 0.25, 0, 4), (0, 0)])
def test_t16_gaussian_quadrature(spectrum, record_property):
    integral, _ = quad(gaussian_iv, 0, 1, args=(spectrum,))
    closed = integrated_gaussian_iv(spectrum)
    record_property("quadrature", integral)
    record_property("closed", closed)
    if not any(spectrum):
        assert closed == integral == 0
    else:
        assert abs(integral / closed - 1) <= 1e-6
    # Doubling every input multiplies each covariance eigenvalue by four.
    assert integrated_gaussian_iv(4 * np.array(spectrum)) == 2 * closed


def test_invalid_spectrum_and_endpoint():
    for spectrum in [(), (-1,), (np.nan,), (np.inf,)]:
        with pytest.raises(ValueError):
            integrated_gaussian_iv(spectrum)
    with pytest.raises(ValueError):
        gaussian_iv(1, (1,))
    with pytest.raises(ValueError):
        two_atom_velocity(0, 1, 1)
