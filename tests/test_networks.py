"""Networks against references that assume no product form: the numerically solved Markov chain of each
network, and Buzen's convolution algorithm for the closed case."""
import itertools

import numpy as np
import pytest
from markov import stationary

from analytic_models.networks import jackson, mva, traffic, visit_ratios


def test_jackson_matches_the_markov_chain_of_the_network():
    gamma = [1.0, 0.5]
    routing = [[0.0, 0.7], [0.2, 0.0]]
    mu, servers = [3.0, 2.5], [1, 2]
    cap = 45  # utilisations about 0.43 and 0.28: the truncated tail is below 1e-15
    states = list(itertools.product(range(cap + 1), repeat=2))

    def moves(s):
        for i in range(2):
            up = list(s)
            up[i] += 1
            yield tuple(up), gamma[i]
            if s[i]:
                rate = min(s[i], servers[i]) * mu[i]
                leave = 1 - sum(routing[i])
                down = list(s)
                down[i] -= 1
                yield tuple(down), rate * leave
                for j in range(2):
                    if routing[i][j]:
                        t = list(down)
                        t[j] += 1
                        yield tuple(t), rate * routing[i][j]

    pi = stationary(states, moves)
    means = [sum(p * s[i] for s, p in pi.items()) for i in range(2)]
    net = jackson(gamma, routing, mu, servers)
    assert [st.L for st in net.stations] == pytest.approx(means, rel=1e-8)
    assert net.W == pytest.approx(sum(means) / sum(gamma), rel=1e-8)


def test_traffic_equations():
    lam = traffic([1.0, 0.5], [[0.0, 0.7], [0.2, 0.0]])
    assert lam == pytest.approx([1.1 / 0.86, 0.5 + 0.7 * 1.1 / 0.86])


@pytest.mark.parametrize("routing", [[[0.0, 1.0], [1.0, 0.0]], [[0.6, 0.6], [0.0, 0.0]]])
def test_traffic_refuses_routing_nobody_leaves_or_not_probabilities(routing):
    with pytest.raises(ValueError):
        traffic([1.0, 0.0], routing)


def test_unstable_station_is_named():
    with pytest.raises(ValueError, match="station 1"):
        jackson([1.0, 0.0], [[0.0, 1.0], [0.0, 0.0]], [2.0, 0.9])


def buzen(demands, population):
    """Normalising constants G(0..N) of a closed product-form network of single-server stations."""
    g = np.zeros(population + 1)
    g[0] = 1.0
    for d in demands:
        for n in range(1, population + 1):
            g[n] += d * g[n - 1]
    return g


def test_mva_matches_buzen():
    demands = np.array([0.4, 0.25, 0.6])
    n = 6
    g = buzen(demands, n)
    x = g[n - 1] / g[n]
    q = [sum(d**i * g[n - i] for i in range(1, n + 1)) / g[n] for d in demands]
    r = mva(n, [1.0, 1.0, 1.0], demands)
    assert r.X == pytest.approx(x, rel=1e-12)
    assert r.Q == pytest.approx(q, rel=1e-12)
    assert r.utilisation == pytest.approx(demands * x)
    assert r.Q.sum() == pytest.approx(n)


def test_mva_with_a_delay_station_matches_the_markov_chain():
    routing = np.array([[0.0, 0.7, 0.3], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])
    mu = [2.0, 1.5, 0.8]
    kinds = ["queue", "queue", "delay"]
    n = 5
    states = [s for s in itertools.product(range(n + 1), repeat=3) if sum(s) == n]

    def moves(s):
        for i in range(3):
            if s[i]:
                rate = mu[i] * (s[i] if kinds[i] == "delay" else 1)
                for j in range(3):
                    if routing[i, j]:
                        t = list(s)
                        t[i] -= 1
                        t[j] += 1
                        yield tuple(t), rate * routing[i, j]

    pi = stationary(states, moves)
    throughput0 = sum(p * mu[0] for s, p in pi.items() if s[0])
    means = [sum(p * s[i] for s, p in pi.items()) for i in range(3)]
    v = visit_ratios(routing)
    r = mva(n, v, 1 / np.array(mu), kinds)
    assert r.X == pytest.approx(throughput0, rel=1e-9)
    assert r.Q == pytest.approx(means, rel=1e-9)


def test_visit_ratios():
    v = visit_ratios([[0.0, 0.7, 0.3], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])
    assert v == pytest.approx([1.0, 0.7, 1.0])


@pytest.mark.parametrize("call", [lambda: mva(0, [1.0], [1.0]), lambda: mva(3, [1.0], [1.0], ["multi"]),
                                  lambda: visit_ratios([[0.5, 0.4], [1.0, 0.0]])])
def test_mva_input_checks(call):
    with pytest.raises(ValueError):
        call()
