"""Availability and lifetimes: steady-state availability of a repairable unit, the Weibull lifetime, and
systems of independent units in series, in parallel and k-out-of-n."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from math import comb, exp, gamma

import numpy as np


@dataclass(frozen=True)
class Weibull:
    """mean (MTTF), the reliability R(t) = P(life > t) at the time asked, and the hazard rate there."""
    mean: float
    reliability: float
    hazard: float

    def as_dict(self):
        return asdict(self)


def availability(mtbf: float, mttr: float) -> float:
    """Long-run fraction of time up, for alternating up and repair times of any distribution with these means
    (renewal-reward): MTBF / (MTBF + MTTR)."""
    if not (mtbf > 0 and mttr >= 0):
        raise ValueError("mtbf must be positive and mttr non-negative")
    return mtbf / (mtbf + mttr)


def weibull(shape: float, scale: float, t: float = 0.0) -> Weibull:
    """Weibull lifetime: shape beta (below 1 infant mortality, 1 exponential, above 1 wear-out), scale eta."""
    if not (shape > 0 and scale > 0 and t >= 0):
        raise ValueError("shape and scale must be positive and t non-negative")
    hazard = shape / scale * (t / scale) ** (shape - 1) if t > 0 else (np.inf if shape < 1 else
                                                                       (1 / scale if shape == 1 else 0.0))
    return Weibull(mean=scale * gamma(1 + 1 / shape), reliability=exp(-((t / scale) ** shape)), hazard=hazard)


def _probs(units):
    a = np.asarray(units, float)
    if ((a < 0) | (a > 1)).any():
        raise ValueError("availabilities are probabilities")
    return a


def series(units) -> float:
    """Up only when every unit is up; units fail and are repaired independently."""
    return float(np.prod(_probs(units)))


def parallel(units) -> float:
    """Up when at least one unit is up; independent units."""
    return float(1 - np.prod(1 - _probs(units)))


def k_out_of_n(k: int, n: int, unit: float) -> float:
    """Up when at least k of n identical, independent units are up."""
    if not (0 <= k <= n):
        raise ValueError(f"need 0 <= k <= n, got k={k}, n={n}")
    a = float(_probs([unit])[0])
    return sum(comb(n, i) * a**i * (1 - a) ** (n - i) for i in range(k, n + 1))
