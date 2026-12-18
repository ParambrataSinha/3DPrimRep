"""Synthetic ordering, P1 and P3 checks. Expected values are in TEST_PLAN.md."""

import json
from itertools import permutations

import numpy as np
import pytest

from primrep.data.scaling import SharedStats
from primrep.data.synthetic import chair
from primrep.geometry.boxes import Box, canonicalize
from primrep.orderings import scalar_order
from primrep.predictors.consistency import slot_consistency
from primrep.predictors.distortion import (
    corner_chamfer, distortion, summarize, synthetic_ties, weighted_geometry,
)


RULES = ("volume", "x", "y", "z")
SEAT, LEFT, RIGHT = 17, 93, 4  # Synthetic oracle, deliberately unrelated to key order.
MAGNITUDES = tuple(2.0 ** -i for i in range(7, 12))


def close(observed, expected):
    np.testing.assert_allclose(observed, expected, rtol=1e-9, atol=1e-12)


def boxes(delta):
    parts = chair(delta)
    return {
        SEAT: canonicalize(parts["seat"])[0],
        LEFT: canonicalize(parts["left"])[0],
        RIGHT: canonicalize(parts["right"])[0],
    }


@pytest.mark.parametrize("delta", [-1/2048, 0, 1/2048])
@pytest.mark.parametrize("rule", RULES)
def test_t03_t09_oracle_and_input_permutations(delta, rule):
    shape = boxes(delta)
    expected = {
        "volume": (SEAT, LEFT, RIGHT) if delta >= 0 else (SEAT, RIGHT, LEFT),
        "x": (LEFT, SEAT, RIGHT),
        "y": (LEFT, RIGHT, SEAT),
        "z": (LEFT, SEAT, RIGHT),
    }[rule]
    for original in permutations(shape):
        shuffled = {i: shape[i] for i in original}
        order = scalar_order(shuffled, rule)
        assert order.ids == expected
        inverse = [order.ids.index(i) for i in original]
        np.testing.assert_array_equal(
            order.features(shuffled)[inverse], [shape[i].features() for i in original]
        )
        assert all(shuffled[i] is shape[i] for i in order.ids)


def test_t08_secondary_axes_and_identical_instances():
    def make(x, y, z):
        return Box([x, y, z], [1, 1, 1], np.eye(3))

    for rule, other in [("x", (0, -1, 1)), ("y", (1, 0, -1)), ("z", (-1, 1, 0))]:
        assert scalar_order({2: make(*other), 1: make(0, 0, 0)}, rule).ids == (2, 1)
    shape = {
        7: make(0, 0, 0),
        5: Box([0, 0, 0], [0.5, 2, 1], np.eye(3)),
        3: make(0, 0, 0),
    }
    for rule in RULES:
        for items in permutations(shape.items()):
            order = scalar_order(dict(items), rule)
            assert order.ids == (5, 3, 7)
            ties = synthetic_ties(order, shape)
            assert ties.exact_count == 2 and ties.near_count == 0
            assert ties.exact_fraction == 1


def test_t08_rotation_fallback_and_degenerate_extent():
    c = np.sqrt(0.5)
    tilted = np.array([[c, -c, 0], [c, c, 0], [0, 0, 1]])
    same = {i: Box([0, 0, 0], [1, 1, 1], frame)
            for i, frame in enumerate((np.eye(3), tilted))}
    for rule in RULES:
        assert scalar_order(same, rule).ids == (1, 0)
    # Float64 cannot resolve these corners along x at this offset.
    degenerate = {i: Box([1e20, i, 0], [1, 1, 1], np.eye(3)) for i in range(2)}
    with pytest.raises(ValueError, match="Degenerate"):
        synthetic_ties(scalar_order(degenerate, "x"), degenerate)


def test_t08_exact_near_and_missing_gaps():
    for delta, counts in [(0, (1, 0)), (-1/4096, (0, 1)), (-1/1024, (0, 0))]:
        shape = boxes(delta)
        order = scalar_order(shape, "volume")
        assert order.ids[1] == (LEFT if delta == 0 else RIGHT)
        ties = synthetic_ties(order, shape)
        assert (ties.exact_count, ties.near_count) == counts
        close(ties.gaps[-1], 2 * abs(delta) / (1/16 + abs(delta)))
        assert ties.exact_fraction == counts[0] / 2
        assert ties.near_fraction == counts[1] / 2
        height = synthetic_ties(scalar_order(shape, "y"), shape)
        assert height.exact_fraction == 0.5
        close(height.gaps, [0, 0.5625 / 1.125])
    # Larger volume first even at exactly the near-tie threshold.
    shape = {i: Box([i, 0, 0], [v, 1, 1], np.eye(3)) for i, v in enumerate((99, 100))}
    order = scalar_order(shape, "volume")
    assert order.ids == (1, 0)
    assert synthetic_ties(order, shape).near_count == 1
    single = {0: shape[0]}
    ties = synthetic_ties(scalar_order(single, "x"), single)
    assert ties.exact_fraction is None and ties.near_fraction is None


def test_t08_shape_distance_and_zero_cases():
    a = boxes(0)
    b = dict(reversed(list(a.items())))
    cd = corner_chamfer(a, b)
    assert cd == 0
    x = scalar_order(a, "x").features(a)
    identical = distortion(x, x, cd)
    disagreement = distortion(x, x[::-1], cd)
    for pair in (identical, disagreement):
        assert pair.ratio is None
    assert summarize([identical, disagreement]) == {
        "valid": 0, "identical": 1, "disagreement": 1, "median": None, "p95": None,
    }
    dummy = np.zeros_like(x)
    cases = [identical, disagreement]
    for d in (1, 2, 3):
        changed = dummy.copy()
        changed[0, 0] = d
        cases.append(distortion(dummy, changed, 1))
    summary = summarize(cases)
    assert summary["valid"] == 3 and summary["median"] == 2
    close(summary["p95"], 2.9)
    with pytest.raises(ValueError):
        distortion(x, x[:2], 1)
    # Reverse mean includes 8 zeros, 4 distances of 3 and 4 of 4, giving 1.75.
    unit = Box([0, 0, 0], [1, 1, 1], np.eye(3))
    shifted = Box([4, 0, 0], [1, 1, 1], np.eye(3))
    close(corner_chamfer({0: unit}, {0: unit, 1: shifted}), 0.875)


def test_t03_crossing_sweep(record_property):
    pairs = [(boxes(d), boxes(-d)) for d in MAGNITUDES]
    # One row per real box, once, before comparing any rule.
    stats = SharedStats.fit(np.stack([
        box.features() for pair in pairs for shape in pair for box in shape.values()
    ]))
    close(stats.scale[0], np.sqrt(1/6))
    cds = [corner_chamfer(a, b) for a, b in pairs]
    close(cds, 8 * np.array(MAGNITUDES) / 3)
    record_property("magnitude", json.dumps(MAGNITUDES))
    record_property("chamfer", json.dumps(cds))
    record_property("width_std", json.dumps(float(stats.scale[3])))
    totals = []
    for rule in RULES:
        rows, metrics, ties = [], [], []
        for (a, b), cd in zip(pairs, cds):
            for shape in (a, b):
                order = scalar_order(shape, rule)
                features = order.features(shape)
                z = weighted_geometry(stats, features)
                np.testing.assert_array_equal(
                    z.astype(np.float32), stats.synthetic_slots(features, 3)[0]
                )
                rows.append(z)
                gaps = synthetic_ties(order, shape)
                ties.append([gaps.exact_fraction, gaps.near_fraction])
            metrics.append(distortion(rows[-2], rows[-1], cd))
        ratios = [p.ratio for p in metrics]
        if rule == "volume":
            close([p.representation_distance for p in metrics], 2)
            close(ratios, 3 / (4 * np.array(MAGNITUDES)))
            close(np.array(ratios[1:]), 2 * np.array(ratios[:-1]))
        else:
            close(ratios, np.sqrt(6) / stats.scale[3])
        result = slot_consistency(rows, np.ones((len(rows), 3), dtype=bool))
        assert result.counts == (10, 10, 10)
        assert result.rotation.score is None
        blocks = {k: getattr(result, k) for k in ("overall", "center", "lengths", "rotation")}
        totals.append([block.total for block in blocks.values()])
        record_property(rule, json.dumps({
            "ratios": ratios, "summary": summarize(metrics),
            "exact_near_fractions": ties, "occupancy": result.counts,
            "p3": {k: {"within": d.within, "total": d.total, "score": d.score}
                   for k, d in blocks.items()},
        }, allow_nan=False))
    for total in totals[1:]:
        close(total, totals[0])


def test_t03_p3_two_leg_oracle_and_undefined_blocks():
    x = np.zeros((2, 2, 12))
    x[:, :, 0] = [-0.5, 0.5]
    mask = np.ones((2, 2), dtype=bool)
    stable = slot_consistency(x, mask)
    x[1] = x[1, ::-1].copy()
    swapped = slot_consistency(x, mask)
    assert stable.center.score == stable.overall.score == 1
    assert swapped.center.score == swapped.overall.score == 0
    assert stable.overall.total == swapped.overall.total == 1
    assert stable.lengths.score is None and swapped.rotation.score is None
    assert slot_consistency(np.full_like(x, 0.1), mask).overall.score is None


def test_t03_p3_valid_observations_and_padding():
    x = np.zeros((3, 2, 12))
    x[:, 0, 0] = [0, 2, 4]
    x[0, 1, 0] = 8
    mask = np.array([[True, True], [True, False], [True, False]])
    observed = slot_consistency(x, mask)
    assert observed.overall.within == 8 and observed.overall.total == 35
    close(observed.overall.score, 1 - 8/35)
    masked = np.pad(mask, ((0, 0), (0, 3)))
    padded = np.pad(x, ((0, 0), (0, 3), (0, 0)))
    padded[~masked] = np.nan
    extra = slot_consistency(padded, masked)
    assert extra.overall == observed.overall
    assert extra.counts == (3, 1, 0, 0, 0)
    assert extra.low_support == (1, 2, 3, 4)
    assert slot_consistency(x, np.zeros_like(mask)).overall.score is None
