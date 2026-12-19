"""D009-C spectra, exact finite posteriors and paired uncertainty."""
import numpy as np

from primrep.predictors.analytic import gaussian_iv, integrated_gaussian_iv
from primrep.retrieval.verify import require

TIMES = (.3, .4, .5, .6, .7)
FIELDS = ("iv", "ess", "peak", "less", "equal", "more")


def spectrum(x):
    x = np.asarray(x, dtype=np.float64)
    require(x.ndim == 2 and x.size and np.isfinite(x).all(), "Invalid clean matrix")
    a = (x - x.mean(0)) / np.sqrt(len(x))
    s = np.linalg.svd(a, compute_uv=False)
    eigen = s**2
    value = integrated_gaussian_iv(eigen)
    eps = np.finfo(float).eps * max(x.shape)
    direct = np.linalg.eigvalsh(a.T @ a)
    require(direct.min() >= -eps * max(1., direct.max()), "Indefinite covariance")
    check = integrated_gaussian_iv(np.maximum(direct, 0))
    require(np.isclose(value, check, rtol=1e-6, atol=1e-10), "Covariance mismatch")
    return dict(integral=value, per_coordinate=value/x.shape[1], covariance_check=check,
                eigenvalues=eigen.tolist(), trace=float(eigen.sum()),
                rank=int((s > eps*s[0]).sum()), dimensions=x.shape[1],
                instantaneous=[gaussian_iv(t, eigen) for t in TIMES])


def batch_posterior(ref, y, t):
    """Exact finite prior. Recompute small residuals without moment subtraction."""
    require(0 <= t < 1 and ref.ndim == y.ndim == 2 and len(ref) and len(y)
            and ref.dtype == y.dtype == np.float64 and np.isfinite(ref).all()
            and np.isfinite(y).all(), "Bad FM inputs")
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        var = (1-t)**2
        norm = np.einsum("ij,ij->i", ref, ref)
        logits = (t*(y @ ref.T) - .5*t*t*norm) / var
        w = np.exp(logits - logits.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        mean = w @ ref
        second = w @ norm
        scatter = second - np.einsum("ij,ij->i", mean, mean)
        for j in np.flatnonzero(scatter <= 1e-6*np.maximum(1., second)):
            delta = ref - mean[j]
            scatter[j] = w[j] @ np.einsum("ij,ij->i", delta, delta)
        iv = scatter / var
    require(np.isfinite(iv).all() and (iv >= 0).all() and (w >= 0).all()
            and np.allclose(w.sum(1), 1., atol=1e-10, rtol=1e-10), "Invalid posterior")
    return w, iv


def observe(ref, rc, queries, qc, noise, t):
    """Two queries per batch. Keep all draws, never allocate a B x N x D array."""
    result = np.empty((*noise.shape[:2], len(FIELDS)))
    for begin in range(0, len(qc), 2):
        s = slice(begin, begin+2)
        states = t*queries[s, None] + (1-t)*noise[s]
        w, iv = batch_posterior(ref, states.reshape(-1, ref.shape[1]), t)
        n = np.repeat(qc[s], noise.shape[1])[:, None]
        mass = [(w * mask).sum(1) for mask in (rc < n, rc == n, rc > n)]
        require(np.allclose(sum(mass), 1., atol=1e-10, rtol=1e-10), "Mass partition")
        result[s] = np.column_stack([iv, 1/(w*w).sum(1), w.max(1), *mass]).reshape(result[s].shape)
    return result


def bootstrap(strata):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(20261220, spawn_key=(1,))))
    return np.hstack([rng.choice(ids, (1000, len(ids))) for k in np.unique(strata)
                      for ids in [np.flatnonzero(strata == k)]])


def estimate(iv, draws):
    means = iv.mean(1)
    se = np.sqrt(iv.var(1, ddof=1).sum()/iv.shape[1])/len(iv)
    interval = np.percentile(means[draws].mean(1), [2.5, 97.5])
    return dict(mean=float(means.mean()), per_coordinate=float(means.mean()/663),
                mc_se=float(se), query_ci95=interval.tolist())


def support(data, available):
    ess, peak = data[..., 1], data[..., 2]
    low, high = ess < 2, peak >= .99
    rate = float((low | high).mean())
    return dict(queries=len(data), ess_mean=float(ess.mean()), ess_median=float(np.median(ess)),
                ess_p05=float(np.percentile(ess, 5)), peak_mean=float(peak.mean()),
                low_rate=float(low.mean()), high_rate=float(high.mean()), union_rate=rate,
                warning=rate >= .5, mass=data[..., 3:].mean((0, 1)).tolist(),
                mean_available=available.mean(0).tolist())
