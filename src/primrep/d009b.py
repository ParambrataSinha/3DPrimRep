"""Reproducible synthetic P2 validation. Write portable measurements to stdout."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json

import numpy as np

from primrep.data.scaling import SharedStats
from primrep.data.synthetic import chair
from primrep.geometry.boxes import canonicalize
from primrep.orderings import scalar_order
from primrep.predictors.analytic import gaussian_iv, integrated_gaussian_iv
from primrep.predictors.distortion import weighted_geometry
from primrep.predictors.empirical import Posterior, posterior


RULES = ("volume", "x", "y", "z")
TIMES = (0.3, 0.4, 0.5, 0.6, 0.7)
REFERENCES = tuple(sign * 2.0**-i for i in range(7, 12) for sign in (1, -1))
QUERIES = tuple(sign * 3 * 2.0**-i for i in range(9, 13) for sign in (1, -1))
SEED = 20261219
DRAWS = 256
# Physical noise-bank order. Only opaque IDs reach the geometric sorter.
PARTS = ("seat", "left", "right")
IDS = (17, 93, 4)


def _boxes(delta):
    raw = chair(delta)
    return {i: canonicalize(raw[name])[0] for i, name in zip(IDS, PARTS)}


def _identity(rows):
    return sha256(np.asarray(rows, dtype="<f8").tobytes(order="C")).hexdigest()


@dataclass(frozen=True)
class View:
    references: np.ndarray
    queries: np.ndarray
    noise: np.ndarray

    def states(self, time):
        return time * self.queries[:, None, :] + (1 - time) * self.noise

    def evaluate(self, time):
        return posterior(self.references, self.states(time), time)


def prepare(query_ids=QUERIES):
    """Fit only on reference rows, then permute each query and its own noise."""
    if not len(query_ids) or set(REFERENCES).intersection(query_ids):
        raise ValueError("Use a disjoint, nonempty query pool")
    refs = [_boxes(delta) for delta in REFERENCES]
    queries = [_boxes(delta) for delta in query_ids]
    stats = SharedStats.fit(np.stack([b.features() for ref in refs for b in ref.values()]))
    rng = np.random.Generator(np.random.PCG64(SEED))
    bank = rng.standard_normal((len(queries), DRAWS, len(PARTS), 12))
    views = {}
    for rule in RULES:
        rows, permutations = [], []
        for shape in refs + queries:
            order = scalar_order(shape, rule)
            rows.append(weighted_geometry(stats, order.features(shape)).ravel())
            permutations.append([IDS.index(i) for i in order.ids])
        noise = np.stack([
            sample[:, perm, :].reshape(DRAWS, -1)
            for sample, perm in zip(bank, permutations[len(refs):], strict=True)
        ])
        views[rule] = View(np.stack(rows[:len(refs)]), np.stack(rows[len(refs):]), noise)

    inputs = {
        "reference_delta": list(REFERENCES), "query_delta": list(query_ids),
        "channel_mean": stats.mean.tolist(), "channel_scale": stats.scale.tolist(),
        "seed": SEED, "generator": "PCG64", "dtype": "float64",
        "noise_axes": ["query", "draw", "primitive", "channel"],
        "primitives": list(PARTS), "noise_shape": list(bank.shape),
        "noise_sha256_le_c_order": _identity(bank),
        "times": list(TIMES), "rules": list(RULES),
    }
    return inputs, views


def monte_carlo(samples):
    """Rows are fixed queries. Only variation over draws contributes to SE."""
    n_queries, n_draws = samples.shape
    means = samples.mean(axis=1)
    variance = samples.var(axis=1, ddof=1).sum() / (n_draws * n_queries**2)
    return {"mean": float(means.mean()), "mc_se": float(np.sqrt(variance)),
            "per_query_means": means.tolist()}


def sign_masses(weights, reference_delta):
    """Synthetic oracle only. Sign labels never enter posterior evaluation."""
    delta = np.asarray(reference_delta)
    if delta.shape != (weights.shape[-1],) or not np.all(np.isfinite(delta) & (delta != 0)):
        raise ValueError("Each reference must have a finite nonzero perturbation")
    return weights[..., delta > 0].sum(axis=-1), weights[..., delta < 0].sum(axis=-1)


def support(result: Posterior, reference_delta):
    size, peak = result.effective_size, result.peak_weight
    positive, negative = sign_masses(result.weights, reference_delta)
    return {
        "ess_mean": float(size.mean()), "ess_median": float(np.median(size)),
        "ess_p05": float(np.percentile(size, 5)), "peak_mean": float(peak.mean()),
        "fraction_ess_below_2": float((size < 2).mean()),
        "fraction_peak_at_least_0.99": float((peak >= 0.99).mean()),
        "positive_mean": float(positive.mean()), "negative_mean": float(negative.mean()),
        "minority_mean": float(np.minimum(positive, negative).mean()),
    }


def measure():
    inputs, views = prepare()
    gaussian, spectra = {}, {}
    for rule, view in views.items():
        r = view.references
        singular = np.linalg.svd(r - r.mean(axis=0), compute_uv=False)
        spectrum = singular**2 / len(r)
        spectra[rule] = spectrum
        gaussian[rule] = {
            "eigenvalues_omitting_extra_null_axes": spectrum.tolist(),
            "integrated_iv": integrated_gaussian_iv(spectrum),
            "reference_sha256": _identity(view.references),
            "query_sha256": _identity(view.queries),
        }

    by_time = {}
    for t in TIMES:
        samples, measurements = {}, {}
        for rule, view in views.items():
            result = view.evaluate(t)
            samples[rule] = result.iv
            iv = monte_carlo(result.iv)
            measurements[rule] = {
                "empirical_iv": iv,
                "mean_per_coordinate": iv["mean"] / view.references.shape[1],
                "gaussian_iv": gaussian_iv(t, spectra[rule]),
                "support": support(result, REFERENCES),
            }
        paired = {f"{a}-{b}": monte_carlo(samples[a] - samples[b])
                  for a, b in combinations(RULES, 2)}
        by_time[str(t)] = {"measurements": measurements, "paired_differences": paired}
    return {"experiment": "E-WP01-003", "inputs": inputs,
            "reference_gaussian": gaussian, "by_time": by_time}


if __name__ == "__main__":
    print(json.dumps(measure(), allow_nan=False, indent=2))
