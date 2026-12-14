"""Single-station formulas against exact independent references: the birth-death chain of M/M/c, the factorial
form of Erlang B, and the reductions between models. A seeded simulation of M/G/1 is the secondary check."""
from math import factorial

import numpy as np
import pytest

from analytic_models import check
from analytic_models.queues import erlang_b, erlang_c, ggc, mg1, mm1, mmc, mmcc


def birth_death(lam, mu, c, size=4000, capacity=None):
    """Stationary law of the M/M/c (or M/M/c/K) birth-death chain, truncated at `size` states."""
    top = size if capacity is None else capacity
    p = np.ones(top + 1)
    for n in range(1, top + 1):
        p[n] = p[n - 1] * lam / (min(n, c) * mu)
    return p / p.sum()


@pytest.mark.parametrize("lam,mu,c", [(4.0, 1.5, 3), (0.7, 1.0, 1), (9.5, 1.0, 12), (45.0, 1.0, 50)])
def test_mmc_matches_the_birth_death_chain(lam, mu, c):
    p = birth_death(lam, mu, c)
    n = np.arange(len(p))
    L = float(n @ p)
    Lq = float(np.maximum(n - c, 0) @ p)
    m = mmc(lam, mu, c)
    assert m.L == pytest.approx(L, rel=1e-9)
    assert m.Lq == pytest.approx(Lq, rel=1e-9)
    assert m.p_wait == pytest.approx(p[c:].sum(), rel=1e-9)
    assert m.W == pytest.approx(L / lam, rel=1e-9) and m.Wq == pytest.approx(Lq / lam, rel=1e-9)
    assert m.rho == pytest.approx(lam / (c * mu))


def test_mm1_textbook_values():
    m = mm1(1.0, 2.0)
    assert (m.L, m.Lq, m.W, m.Wq, m.p_wait) == pytest.approx((1.0, 0.5, 1.0, 0.5, 0.5))


@pytest.mark.parametrize("a,c", [(2.0, 1), (5.0, 7), (11.3, 15)])
def test_erlang_b_matches_the_factorial_form(a, c):
    expected = (a**c / factorial(c)) / sum(a**k / factorial(k) for k in range(c + 1))
    assert erlang_b(a, c) == pytest.approx(expected, rel=1e-12)


def test_erlang_b_large_c_stays_finite_and_matches_the_loss_chain():
    a, c = 480.0, 500
    p = birth_death(a, 1.0, c, capacity=c)
    assert erlang_b(a, c) == pytest.approx(p[c], rel=1e-9)
    assert erlang_c(a, c) == pytest.approx(mmc(a, 1.0, c).p_wait)


def test_loss_system_carried_load():
    r = mmcc(8.0, 1.0, 10)
    p = birth_death(8.0, 1.0, 10, capacity=10)
    assert r.p_block == pytest.approx(p[10]) and r.carried == pytest.approx(np.arange(11) @ p)


@pytest.mark.parametrize("call", [lambda: mmc(3.0, 1.0, 3), lambda: mmc(5.0, 1.0, 2), lambda: mg1(1.0, 1.0, 0.5),
                                  lambda: mmc(1.0, 1.0, 0), lambda: mmc(1.0, 1.0, 1.5), lambda: mmc(-1, 1.0)])
def test_unstable_or_invalid_input_raises(call):
    with pytest.raises(ValueError):
        call()


def test_mg1_reduces_to_mm1_and_md1_halves_the_queue():
    m = mm1(0.8, 1.0)
    assert mg1(0.8, 1.0, 1.0).as_dict() == pytest.approx(m.as_dict())
    assert mg1(0.8, 1.0, 0.0).Lq == pytest.approx(m.Lq / 2)


def test_ggc_is_exact_where_it_should_be():
    assert ggc(4.0, 1.5, 3, 1.0, 1.0).as_dict() == pytest.approx(mmc(4.0, 1.5, 3).as_dict())
    assert ggc(0.6, 1.0, 1, 1.0, 2.5).as_dict() == pytest.approx(mg1(0.6, 1.0, 2.5).as_dict())


@pytest.mark.parametrize("q", [mmc(4.0, 1.5, 3), mg1(0.5, 1.2, 3.0), ggc(2.0, 1.0, 3, 0.5, 2.0)])
def test_little_holds(q):
    lam = q.L / q.W
    assert q.Lq == pytest.approx(lam * q.Wq)  # Little in the queue
    assert q.L - q.Lq == pytest.approx(lam * (q.W - q.Wq))  # and in service: the mean number of busy servers


def lindley(lam, service, n, rng):
    """Waiting times of n customers in a FCFS single-server queue: W(k+1) = max(0, W(k) + S(k) - A(k+1))."""
    a = rng.exponential(1 / lam, n)
    s = service(n)
    w = np.empty(n)
    w[0] = 0.0
    for k in range(n - 1):
        w[k + 1] = max(0.0, w[k] + s[k] - a[k + 1])
    return w


@pytest.mark.slow
def test_mg1_against_a_seeded_simulation():
    lam, mean, scv = 0.75, 1.0, 2.0
    sigma = np.sqrt(np.log(1 + scv))  # lognormal with this mean and squared coefficient of variation
    rng = np.random.default_rng(7)
    service = lambda n: rng.lognormal(np.log(mean) - sigma**2 / 2, sigma, n)
    reps = [lindley(lam, service, 60_000, rng)[10_000:].mean() for _ in range(20)]
    v = check.compare("Wq", mg1(lam, mean, scv).Wq, reps)
    assert v.agrees, v.line()
