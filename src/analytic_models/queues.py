"""Single-station queues: M/M/c through Erlang C, the Erlang B loss system, M/G/1 through
Pollaczek-Khinchine, and the Allen-Cunneen approximation for G/G/c.

Rates are per unit of time, so W and Wq come in the same unit. An unstable station (offered load at or above
the number of servers) raises ValueError: its steady state does not exist, and any number would mislead a
check."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Queue:
    """Steady-state means of a station: L and Lq customers in system and in queue, W and Wq the time in system
    and in queue, rho the utilisation per server, p_wait the probability an arrival waits."""
    rho: float
    L: float
    Lq: float
    W: float
    Wq: float
    p_wait: float

    def as_dict(self) -> dict[str, float]:
        return asdict(self)


@dataclass(frozen=True)
class Loss:
    """Erlang B loss system: p_block the probability an arrival is lost, carried the mean number of busy
    servers (also L), rho the utilisation per server."""
    p_block: float
    carried: float
    rho: float

    def as_dict(self) -> dict[str, float]:
        return asdict(self)


def _positive(**kw):
    for k, v in kw.items():
        if not v > 0:
            raise ValueError(f"{k} must be positive, got {v}")


def _servers(c):
    if int(c) != c or c < 1:
        raise ValueError(f"c must be a positive integer, got {c}")
    return int(c)


def erlang_b(a: float, c: int) -> float:
    """Blocking probability of c servers offered a erlangs."""
    c = _servers(c)
    if a < 0:
        raise ValueError(f"offered load must be non-negative, got {a}")
    # The recursion B(k) = a B(k-1) / (k + a B(k-1)) stays in [0, 1]; the factorial form overflows past c ~ 170.
    b = 1.0
    for k in range(1, c + 1):
        b = a * b / (k + a * b)
    return b


def erlang_c(a: float, c: int) -> float:
    """Probability that an arrival waits in M/M/c with offered load a = lam/mu < c."""
    c = _servers(c)
    if not a < c:
        raise ValueError(f"unstable: offered load {a} is not below {c} servers")
    b = erlang_b(a, c)
    return c * b / (c - a * (1 - b))


def mmc(lam: float, mu: float, c: int = 1) -> Queue:
    """M/M/c, FCFS, infinite waiting room: Poisson arrivals at rate lam, exponential service at rate mu per server."""
    _positive(lam=lam, mu=mu)
    c = _servers(c)
    a = lam / mu
    pw = erlang_c(a, c)
    lq = pw * a / (c - a)
    wq = lq / lam
    w = wq + 1 / mu
    return Queue(rho=a / c, L=lam * w, Lq=lq, W=w, Wq=wq, p_wait=pw)


def mm1(lam: float, mu: float) -> Queue:
    return mmc(lam, mu, 1)


def mmcc(lam: float, mu: float, c: int) -> Loss:
    """M/M/c/c (Erlang B): no waiting room, a blocked arrival is lost. B holds for any service distribution with
    mean 1/mu (insensitivity), so the card applies it to M/G/c/c too."""
    _positive(lam=lam, mu=mu)
    c = _servers(c)
    a = lam / mu
    b = erlang_b(a, c)
    carried = a * (1 - b)
    return Loss(p_block=b, carried=carried, rho=carried / c)


def mg1(lam: float, mean_service: float, scv_service: float) -> Queue:
    """M/G/1, FCFS: Pollaczek-Khinchine. scv_service is the squared coefficient of variation of the service time
    (variance / mean^2): 1 for exponential, 0 for deterministic."""
    _positive(lam=lam, mean_service=mean_service)
    if scv_service < 0:
        raise ValueError(f"scv_service must be non-negative, got {scv_service}")
    rho = lam * mean_service
    if not rho < 1:
        raise ValueError(f"unstable: utilisation {rho} is not below 1")
    second_moment = (1 + scv_service) * mean_service**2
    wq = lam * second_moment / (2 * (1 - rho))
    w = wq + mean_service
    return Queue(rho=rho, L=lam * w, Lq=lam * wq, W=w, Wq=wq, p_wait=rho)


def ggc(lam: float, mu: float, c: int, scv_arrival: float, scv_service: float) -> Queue:
    """G/G/c, approximately (Allen-Cunneen): the M/M/c waiting time scaled by (ca2 + cs2) / 2. Exact for M/M/c
    and, with c = 1 and Poisson arrivals, equal to Pollaczek-Khinchine; otherwise an approximation (the card
    gives its error). p_wait is the M/M/c value, not corrected."""
    if scv_arrival < 0 or scv_service < 0:
        raise ValueError("squared coefficients of variation must be non-negative")
    m = mmc(lam, mu, c)
    wq = m.Wq * (scv_arrival + scv_service) / 2
    w = wq + 1 / mu
    return Queue(rho=m.rho, L=lam * w, Lq=lam * wq, W=w, Wq=wq, p_wait=m.p_wait)
