"""One-dimensional FM checks and Gaussian VIV for known spectra."""

from math import exp, fsum, isfinite, pi, sqrt


def two_atom_velocity(state: float, time: float, gap: float) -> tuple[float, float]:
    """Conditional mean and variance of velocity for equal atoms at ±gap/2."""
    if not all(map(isfinite, (state, time, gap))) or not 0 <= time < 1 or gap <= 0:
        raise ValueError("Expected finite state, 0 <= time < 1 and positive finite gap")
    noise = 1 - time
    # The log posterior odds cancel the common Gaussian density term.
    odds = time * gap * state / noise**2
    ratio = exp(-abs(odds))
    small, large = ratio / (1 + ratio), 1 / (1 + ratio)
    left, right = (small, large) if odds >= 0 else (large, small)
    mean = ((right - left) * gap / 2 - state) / noise
    variance = left * right * (gap / noise) ** 2
    return mean, variance


def wall_slope(time: float, gap: float) -> float:
    """Exact slope of the conditional mean field at the atomic midpoint."""
    if not 0 <= time < 1 or not isfinite(gap) or gap <= 0:
        raise ValueError("Expected 0 <= time < 1 and positive finite gap")
    return time * gap**2 / (4 * (1 - time) ** 3) - 1 / (1 - time)


def _spectrum(eigenvalues):
    values = tuple(float(v) for v in eigenvalues)
    if not values or any(v < 0 or not isfinite(v) for v in values):
        raise ValueError("Expected a nonempty, finite, nonnegative spectrum")
    return values


def gaussian_iv(time: float, eigenvalues) -> float:
    """Instantaneous variance. Null directions contribute zero even as t → 1."""
    if not 0 <= time < 1:
        raise ValueError("Expected 0 <= time < 1")
    return fsum(v / ((1 - time) ** 2 + time**2 * v) for v in _spectrum(eigenvalues) if v)


def integrated_gaussian_iv(eigenvalues) -> float:
    """Closed-form integral over the full time interval."""
    return (pi / 2) * fsum(sqrt(v) for v in _spectrum(eigenvalues))
