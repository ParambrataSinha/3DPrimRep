import numpy as np
import pytest

from primrep.batch_l import paired, split, validate
from primrep.predictors.empirical import posterior
from primrep.predictors.real_p2 import batch_posterior, bootstrap, estimate, observe, spectrum, support


def test_split():
    pool = {str(i): (3, 7, 11, 17)[i % 4] for i in range(2950)}
    refs, q = split(pool)
    assert (refs, q) == split(dict(reversed(pool.items())))
    assert [sum(pool[g] == n for g in q) for n in (3,7,11,17)] == [32]*4
    for bad in (refs[0], "forbidden", q[0]):
        with pytest.raises(ValueError):
            validate(pool, refs, q[:-1]+[bad])


def test_singular_and_scaling():
    x = np.array([[1., 0, 0], [-1., 0, 0]])
    s = spectrum(x)
    assert s["rank"] == 1
    assert s["integral"] == pytest.approx(np.pi/2, abs=1e-10)
    assert spectrum(np.ones((10, 4)))["integral"] == 0
    x = np.random.default_rng(1).normal(size=(80, 12))
    for z, scale in ((x.reshape(80, 3, 4)[:, ::-1].reshape(80, 12), 1), (-3*x, 3)):
        np.testing.assert_allclose(spectrum(z)["integral"], scale*spectrum(x)["integral"],
                                   atol=1e-10, rtol=1e-10)


@pytest.mark.parametrize("t", [0., .3, .5, .7, .95])
def test_direct(t):
    gen = np.random.default_rng(4)
    ref = gen.normal(size=(31, 9))
    y = gen.normal(size=(6, 9))
    w, iv = batch_posterior(ref, y, t)
    original = posterior(ref, y, t)
    np.testing.assert_allclose(w, original.weights, rtol=1e-10, atol=1e-10)
    np.testing.assert_allclose(iv, original.iv, rtol=1e-10, atol=1e-10)
    if t == 0:
        np.testing.assert_allclose(w, 1/31)
        np.testing.assert_allclose(iv, ref.var(0).sum())
    if t == .95:
        assert (iv >= 0).all() and np.max(w) > .99


def test_concentrated_and_invalid():
    w, iv = batch_posterior(np.array([[0.], [100.]]), np.array([[95.]]), .95)
    assert iv.item() == 0. and w[0,1] == 1
    with pytest.raises(ValueError):
        batch_posterior(np.array([[np.nan]]), np.zeros((1, 1)), .5)


def test_noise_and_support():
    x = np.arange(2*4*3*2).reshape(2,4,3,2)
    noise = paired(x, [[1,0], [2,0,1]]).reshape(x.shape)
    np.testing.assert_array_equal(noise[0], x[0][:, [1,0,2]])
    ref = np.zeros((4,2))
    data = observe(ref, np.arange(4), ref[:2], np.array([1,2]), np.ones((2,4,2)), .5)
    r = support(data, np.array([[1,1,2], [2,1,1]]))
    assert r["mass"] == [.375,.25,.375] and not r["warning"]
    data[0,:,2] = 1
    assert support(data, np.ones((2,3)))["warning"]


def test_paired_uncertainty():
    strata = np.repeat(np.arange(4), 3)
    draws = bootstrap(strata)
    assert (strata[draws] == strata).all()
    x = np.tile([1.,3.], (12, 1))
    assert estimate(x, draws)["mc_se"] == pytest.approx(1/np.sqrt(12))
    assert estimate(x-x, draws)["query_ci95"] == [0., 0.]
