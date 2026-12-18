"""E1–E20 acceptance checks for the D009-B finite-prior diagnostic."""

import json

import numpy as np
import pytest
from scipy.spatial.distance import cdist

from primrep.d009b import (
    DRAWS, QUERIES, REFERENCES, RULES, SEED, TIMES,
    measure, monte_carlo, prepare, sign_masses, support,
)
from primrep.predictors.empirical import posterior


ATOMS = [[-1], [1]]


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=1e-9, atol=1e-12, equal_nan=False)


@pytest.fixture(scope="module")
def prepared():
    return prepare()


def test_e01_midpoint():
    result = posterior(ATOMS, [0], 0.5)
    close(result.weights, [0.5, 0.5])
    close(result.mean, [0])
    close(result.iv, 4)


def test_e02_asymmetric():
    result = posterior(ATOMS, [np.log(3) / 4], 0.5)
    close(result.weights, [0.25, 0.75])
    close(result.mean, [0.5])
    close(result.iv, 3)


def test_e03_trace_not_dimension_mean():
    result = posterior(np.vstack((np.eye(2), -np.eye(2))), [0, 0], 0.5)
    close(result.weights, [0.25] * 4)
    close(result.iv, 4)


def test_e04_coincident_endpoints():
    result = posterior([[1, 2, 3]] * 3, [[0, 1, 2], [3, 4, 5]], 0.7)
    close(result.iv, [0, 0])


def test_e05_pure_noise(prepared):
    for view in prepared[1].values():
        r = view.references
        expected = np.trace(np.cov(r, rowvar=False, ddof=0))
        close(posterior(r, view.noise[0, :3], 0).iv, expected)


def test_e06_normalisation(prepared):
    for view in prepared[1].values():
        for time in TIMES:
            weights = view.evaluate(time).weights
            assert weights.shape == (8, 256, 10)
            assert np.all((weights >= 0) & (weights <= 1))
            np.testing.assert_allclose(weights.sum(axis=-1), 1, rtol=0, atol=1e-12)


def test_e07_explicit_covariance_and_independent_likelihood(prepared):
    for view in prepared[1].values():
        r = view.references
        for time in TIMES:
            noise = 1 - time
            states = view.states(time)[:, 0]
            result = posterior(r, states, time)
            # Ordinary densities are representable on this subset.
            for state, weights, iv in zip(states, result.weights, result.iv, strict=True):
                likelihood = np.array([
                    np.exp(-np.dot(state - time * x, state - time * x) / (2 * noise**2))
                    for x in r
                ])
                p = likelihood / likelihood.sum()
                close(weights, p)
                cov = np.cov(r, rowvar=False, ddof=0, aweights=p)
                close(iv, np.trace(cov) / noise**2)


def test_e08_pairwise_identity(prepared):
    for view in prepared[1].values():
        r = view.references
        squared = cdist(r, r, metric="sqeuclidean")
        for time in TIMES:
            result = posterior(r, view.states(time)[:, -1], time)
            for w, iv in zip(result.weights, result.iv, strict=True):
                close(iv, (w @ squared @ w) / (2 * (1 - time)**2))


def test_e09_reference_permutation(prepared):
    view = prepared[1]["volume"]
    states = view.states(0.6)[0]
    a = posterior(view.references, states, 0.6)
    b = posterior(view.references[::-1], states, 0.6)
    close(a.weights, b.weights[..., ::-1])
    close(a.mean, b.mean)
    close(a.iv, b.iv)
    close(a.effective_size, b.effective_size)


def test_e10_coordinate_permutation(prepared):
    view = prepared[1]["volume"]
    states = view.states(0.4)[0]
    a = posterior(view.references, states, 0.4)
    b = posterior(view.references[:, ::-1], states[:, ::-1], 0.4)
    close(a.weights, b.weights)
    close(a.mean, b.mean[..., ::-1])
    close(a.iv, b.iv)


def test_e11_reject_invalid_data():
    for refs, state in [([], [0]), ([[]], []), (ATOMS, []), (ATOMS, [0, 1]),
                        (ATOMS, [np.nan]), ([[np.inf]], [0]), (ATOMS, [1e300])]:
        with pytest.raises(ValueError):
            posterior(refs, state, 0.5)
    for time in (-0.1, 1, 1.1, np.nan, np.inf):
        with pytest.raises(ValueError):
            posterior(ATOMS, [0], time)


def test_e12_underflow_resistance():
    # Both ordinary densities underflow. Equal distances still give equal weights.
    result = posterior([[-100], [100]], [0], 0.95)
    close(result.weights, [0.5, 0.5])
    close(result.iv, 100**2 / 0.05**2)


def test_e13_uniform_effective_size():
    close(posterior([[0.1]] * 10, [1], 0.3).effective_size, 10)


def test_e14_asymmetric_effective_size():
    close(posterior(ATOMS, [np.log(3) / 4], 0.5).effective_size, 1.6)


def test_e15_disjoint_chairs_and_paired_noise(prepared):
    inputs, views = prepared
    assert len(set(REFERENCES)) == 10 and len(set(QUERIES)) == 8
    assert set(REFERENCES).isdisjoint(QUERIES)
    with pytest.raises(ValueError):
        prepare([REFERENCES[0]])
    bank = np.random.Generator(np.random.PCG64(SEED)).standard_normal((8, 256, 3, 12))
    assert inputs["noise_shape"] == list(bank.shape)
    assert inputs["primitives"] == ["seat", "left", "right"]
    for j, delta in enumerate(QUERIES):
        permutations = {"volume": [0, 1, 2] if delta > 0 else [0, 2, 1],
                        "x": [1, 0, 2], "y": [1, 2, 0], "z": [1, 0, 2]}
        for rule, indices in permutations.items():
            expected = bank[j][:, indices, :].reshape(DRAWS, 36)
            np.testing.assert_array_equal(views[rule].noise[j], expected)


def test_e16_no_query_fitting(prepared):
    inputs, views = prepared
    altered, other = prepare([1/8192] + list(QUERIES[1:]))
    for key in ("channel_mean", "channel_scale"):
        assert inputs[key] == altered[key]
    for rule in RULES:
        np.testing.assert_array_equal(views[rule].references, other[rule].references)
        assert not np.array_equal(views[rule].queries[0], other[rule].queries[0])


def test_e17_spatial_invariance(prepared):
    views = prepared[1]
    for time in TIMES:
        x = views["x"].evaluate(time)
        for rule in ("y", "z"):
            result = views[rule].evaluate(time)
            close(x.weights, result.weights)
            close(x.iv, result.iv)
            close(x.effective_size, result.effective_size)


def test_e18_same_seed_replay():
    report = measure()
    assert json.dumps(report, allow_nan=False) == json.dumps(measure(), allow_nan=False)
    for row in report["by_time"].values():
        assert len(row["paired_differences"]) == 6
        for rule in ("x-y", "x-z", "y-z"):
            close(row["paired_differences"][rule]["mean"], 0)
            close(row["paired_differences"][rule]["mc_se"], 0)


def test_e19_concentration_flags():
    result = posterior(ATOMS, [[-0.95], [0.95]], 0.95)
    stats = support(result, [-1, 1])
    assert stats["fraction_ess_below_2"] == 1
    assert stats["fraction_peak_at_least_0.99"] == 1
    close(stats["minority_mean"], 0)


def test_e20_sign_group_support():
    p = posterior(ATOMS, [np.log(3) / 4], 0.5)
    close(sign_masses(p.weights, [-1, 1]), [0.75, 0.25])
    # Five references in one sign group can dominate even with high ESS.
    p = posterior([[-1]] * 5 + [[1]] * 5, [0.95], 0.95)
    stats = support(p, [-1] * 5 + [1] * 5)
    close(stats["ess_mean"], 5)
    close(stats["peak_mean"], 0.2)
    close(stats["positive_mean"], 1)
    close(stats["minority_mean"], 0)
    with pytest.raises(ValueError):
        sign_masses(p.weights, [0] * 10)


def test_paired_conditional_mc_se():
    # Sample variances 2 and 8. Differences between query means do not enter SE.
    draws = np.array([[1., 3.], [20., 24.]])
    estimate = monte_carlo(draws)
    close(estimate["per_query_means"], [2, 22])
    close(estimate["mean"], 12)
    close(estimate["mc_se"], np.sqrt(10 / 8))
    close(monte_carlo(draws - (draws + 7))["mc_se"], 0)
