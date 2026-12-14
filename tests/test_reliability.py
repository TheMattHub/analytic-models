"""Reliability formulas against enumeration of the system's states, numerical integration of the Weibull law,
and a seeded alternating-renewal simulation as the secondary check."""
import itertools

import numpy as np
import pytest
from scipy import integrate

from analytic_models import check
from analytic_models.reliability import availability, k_out_of_n, parallel, series, weibull

UNITS = [0.9, 0.95, 0.8, 0.99]


def enumerate_up(units, up):
    total = 0.0
    for state in itertools.product([0, 1], repeat=len(units)):
        p = np.prod([a if s else 1 - a for a, s in zip(units, state)])
        total += p * up(state)
    return total


def test_series_and_parallel_match_enumeration():
    assert series(UNITS) == pytest.approx(enumerate_up(UNITS, all))
    assert parallel(UNITS) == pytest.approx(enumerate_up(UNITS, any))


@pytest.mark.parametrize("k", [0, 1, 3, 5])
def test_k_out_of_n_matches_enumeration(k):
    assert k_out_of_n(k, 5, 0.85) == pytest.approx(enumerate_up([0.85] * 5, lambda s: sum(s) >= k))


def test_weibull_mean_and_hazard():
    shape, scale = 2.3, 150.0
    mean = integrate.quad(lambda t: weibull(shape, scale, t).reliability, 0, np.inf)[0]
    assert weibull(shape, scale).mean == pytest.approx(mean, rel=1e-8)
    t, h = 120.0, 1e-4
    density = -(weibull(shape, scale, t + h).reliability - weibull(shape, scale, t - h).reliability) / (2 * h)
    w = weibull(shape, scale, t)
    assert w.hazard == pytest.approx(density / w.reliability, rel=1e-6)
    assert weibull(1.0, 40.0).mean == pytest.approx(40.0)


def test_invalid_input():
    for call in (lambda: availability(0, 1), lambda: k_out_of_n(4, 3, 0.9), lambda: series([1.2])):
        with pytest.raises(ValueError):
            call()


@pytest.mark.slow
def test_availability_against_a_seeded_alternating_renewal_simulation():
    shape, scale, repair_mean = 2.0, 100.0, 8.0
    mtbf = weibull(shape, scale).mean
    rng = np.random.default_rng(11)
    reps = []
    for _ in range(20):
        up = scale * rng.weibull(shape, 5000)
        down = rng.lognormal(np.log(repair_mean) - 0.5, 1.0, 5000)  # mean repair_mean, sigma 1
        reps.append(up.sum() / (up.sum() + down.sum()))
    v = check.compare("availability", availability(mtbf, repair_mean), reps)
    assert v.agrees, v.line()
