"""Networks of queues: open Jackson networks (traffic equations, then each station as M/M/c) and closed
single-class networks by exact mean-value analysis (MVA).

MVA here handles single-server FCFS stations with exponential service and delay (infinite-server) stations.
Multi-server stations need the load-dependent variant, which is not implemented: model a c-server station as
a delay station only when it never queues, otherwise the result is wrong."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .queues import Queue, mmc

KINDS = ("queue", "delay")


@dataclass(frozen=True)
class OpenNetwork:
    """lam: the total arrival rate at each station; stations: each one's M/M/c means; L the mean number in the
    network; W the mean time a customer spends in it (Little's law over the external arrival rate)."""
    lam: np.ndarray
    stations: list[Queue]
    L: float
    W: float


@dataclass(frozen=True)
class ClosedNetwork:
    """X: throughput at the reference station (the one with visit ratio 1); per station: throughput, utilisation,
    mean number Q and residence time R per cycle; cycle the mean time of one cycle at the reference station."""
    X: float
    throughput: np.ndarray
    utilisation: np.ndarray
    Q: np.ndarray
    R: np.ndarray
    cycle: float


def traffic(arrivals, routing) -> np.ndarray:
    """Solve lam = arrivals + routing' lam. routing[i, j] is the probability that a customer leaving i goes to j;
    each row sums to at most 1, the rest leaves the network."""
    g = np.asarray(arrivals, float)
    p = np.asarray(routing, float)
    n = len(g)
    if p.shape != (n, n):
        raise ValueError(f"routing must be {n}x{n}, got {p.shape}")
    if (p < 0).any() or (p.sum(axis=1) > 1 + 1e-12).any():
        raise ValueError("routing rows must be probabilities summing to at most 1")
    if (g < 0).any():
        raise ValueError("arrival rates must be non-negative")
    # Every customer must eventually leave: otherwise I - P' is singular, or the solve returns rates that grow
    # without bound.
    if max(abs(np.linalg.eigvals(p))) >= 1 - 1e-12:
        raise ValueError("some customers never leave the network (spectral radius of routing is 1)")
    return np.linalg.solve(np.eye(n) - p.T, g)


def jackson(arrivals, routing, mu, servers=None) -> OpenNetwork:
    """Open Jackson network: Poisson external arrivals, Markovian routing, exponential service at rate mu per
    server, FCFS. Each station behaves as an independent M/M/c at its total arrival rate (product form)."""
    lam = traffic(arrivals, routing)
    mu = np.asarray(mu, float)
    c = np.ones(len(lam), int) if servers is None else np.asarray(servers, int)
    stations = []
    for i, (li, mi, ci) in enumerate(zip(lam, mu, c)):
        if li == 0:
            stations.append(Queue(rho=0.0, L=0.0, Lq=0.0, W=1 / mi, Wq=0.0, p_wait=0.0))
            continue
        try:
            stations.append(mmc(li, mi, int(ci)))
        except ValueError as e:
            raise ValueError(f"station {i}: {e}") from None
    total = sum(s.L for s in stations)
    return OpenNetwork(lam=lam, stations=stations, L=total, W=total / float(np.sum(arrivals)))


def visit_ratios(routing, reference: int = 0) -> np.ndarray:
    """Visit ratios of a closed network: v = v P with v[reference] = 1. Each row of routing sums to 1."""
    p = np.asarray(routing, float)
    n = len(p)
    if not np.allclose(p.sum(axis=1), 1):
        raise ValueError("in a closed network every routing row sums to 1")
    a = (np.eye(n) - p).T
    a[reference] = 0
    a[reference, reference] = 1
    b = np.zeros(n)
    b[reference] = 1
    return np.linalg.solve(a, b)


def mva(population: int, visits, service_times, kinds=None, think_time: float = 0.0) -> ClosedNetwork:
    """Exact MVA for a closed single-class network of `population` customers. visits are visit ratios (the
    reference station has 1); service_times the mean service per visit; kinds 'queue' (one exponential FCFS
    server) or 'delay' (no queueing). think_time is a delay outside the stations, as in a terminal model."""
    if int(population) != population or population < 1:
        raise ValueError(f"population must be a positive integer, got {population}")
    v = np.asarray(visits, float)
    s = np.asarray(service_times, float)
    kinds = ["queue"] * len(v) if kinds is None else list(kinds)
    if not set(kinds) <= set(KINDS):
        raise ValueError(f"kinds are {KINDS}, got {sorted(set(kinds) - set(KINDS))}")
    demand = v * s
    delay = np.array([k == "delay" for k in kinds])
    q = np.zeros(len(v))
    for n in range(1, int(population) + 1):
        # Arrival theorem: an arriving customer sees the network with one customer fewer in steady state.
        r = np.where(delay, demand, demand * (1 + q))
        x = n / (think_time + r.sum())
        q = x * r
    return ClosedNetwork(X=x, throughput=x * v, utilisation=x * demand, Q=q, R=r, cycle=think_time + r.sum())
