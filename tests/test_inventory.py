"""Inventory models against the textbook closed forms for normal demand, brute force over the order quantity
for discrete demand, and a seeded simulation of the base-stock dynamics (with an order pipeline, not the
inventory-position identity) as the secondary check."""
import numpy as np
import pytest
from scipy import stats

from analytic_models import check
from analytic_models.inventory import base_stock, base_stock_cost, lead_time_demand, newsvendor


def test_newsvendor_normal_closed_form():
    cu, co, mu, sigma = 3.0, 1.0, 100.0, 20.0
    z = stats.norm.ppf(cu / (cu + co))
    r = newsvendor(cu, co, stats.norm(mu, sigma))
    assert r.q == pytest.approx(mu + z * sigma)
    assert r.cost == pytest.approx((cu + co) * sigma * stats.norm.pdf(z), rel=1e-7)
    assert r.p_no_stockout == pytest.approx(0.75)


def expected_cost(q, cu, co, dist, top=400):
    k = np.arange(top)
    p = dist.pmf(k)
    return float(np.sum((cu * np.maximum(k - q, 0) + co * np.maximum(q - k, 0)) * p))


def test_newsvendor_poisson_is_the_brute_force_optimum():
    cu, co, d = 5.0, 2.0, stats.poisson(30)
    costs = [expected_cost(q, cu, co, d) for q in range(80)]
    r = newsvendor(cu, co, d)
    assert r.q == int(np.argmin(costs))
    assert r.cost == pytest.approx(min(costs), rel=1e-10)


def test_base_stock_normal_closed_form():
    h, b, mu, sigma, lead = 1.0, 9.0, 50.0, 10.0, 2
    z = stats.norm.ppf(b / (b + h))
    s = sigma * np.sqrt(lead + 1)
    r = base_stock(h, b, stats.norm(mu, sigma), lead)
    assert r.S == pytest.approx(mu * (lead + 1) + z * s)
    assert r.cost == pytest.approx((h + b) * s * stats.norm.pdf(z), rel=1e-7)


def test_base_stock_poisson_is_the_brute_force_optimum():
    h, b, lead = 1.0, 4.0, 3
    d = stats.poisson(6 * (lead + 1))
    costs = [expected_cost(s, b, h, d) for s in range(80)]
    r = base_stock(h, b, stats.poisson(6), lead)
    assert r.S == int(np.argmin(costs)) and r.cost == pytest.approx(min(costs), rel=1e-10)


def test_lead_time_demand_refuses_other_families():
    with pytest.raises(ValueError, match="not a closed form"):
        lead_time_demand(stats.gamma(2.0), 1)


def simulate_base_stock(S, lead, demand, periods, rng):
    """Mean end-of-period on-hand and backorders. At the start of each period the review orders the previous
    period's demand; an order placed in period t arrives at the start of period t + lead, before demand."""
    net = S  # on hand minus backorders
    orders = []  # (arrival period, quantity), in order of arrival
    last = 0
    on, back = [], []
    for t in range(periods):
        orders.append((t + lead, last))
        while orders and orders[0][0] <= t:
            net += orders.pop(0)[1]
        last = demand(rng)
        net -= last
        on.append(max(net, 0)), back.append(max(-net, 0))
    return np.mean(on[500:]), np.mean(back[500:])


@pytest.mark.slow
def test_base_stock_against_a_seeded_simulation():
    h, b, lead = 1.0, 4.0, 2
    r = base_stock(h, b, stats.poisson(6), lead)
    rng = np.random.default_rng(3)
    reps = [simulate_base_stock(r.S, lead, lambda g: g.poisson(6), 20_000, rng) for _ in range(20)]
    verdicts = check.compare_all(r, {"on_hand": [x[0] for x in reps], "backorders": [x[1] for x in reps]})
    assert all(v.agrees for v in verdicts), [v.line() for v in verdicts]


def test_base_stock_cost_at_a_given_level():
    d = stats.norm(100, 15)
    r = base_stock_cost(100.0, 1.0, 1.0, d)
    assert r.on_hand == pytest.approx(r.backorders) and r.p_no_stockout == pytest.approx(0.5)
