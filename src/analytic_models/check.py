"""Check simulation results against a closed form: the validation step of a simulation model.

A simulation gives a confidence interval per metric, from independent replications (one mean per replication,
warm-up removed). The closed form agrees when it lies inside the interval, widened by `tolerance` (a relative
allowance for an approximate closed form, zero for an exact one). Disagreement on a configuration the closed
form covers exactly means the model, its warm-up or its run length is wrong."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class Verdict:
    metric: str
    expected: float
    mean: float
    half_width: float
    agrees: bool
    distance: float  # |mean - expected| in half-widths; above 1 is outside the interval

    def line(self) -> str:
        mark = "agrees" if self.agrees else "DISAGREES"
        return (f"{self.metric:<10} expected {self.expected:>12.6g}   simulated {self.mean:>12.6g} "
                f"± {self.half_width:<10.4g} {mark} ({self.distance:.2f} half-widths)")


def interval(replications, level: float = 0.95) -> tuple[float, float]:
    """Mean and half-width of a Student-t interval over independent replication means."""
    x = np.asarray(replications, float)
    if x.size < 2:
        raise ValueError("an interval needs at least two independent replications")
    half = stats.t.ppf((1 + level) / 2, x.size - 1) * x.std(ddof=1) / np.sqrt(x.size)
    return float(x.mean()), float(half)


def compare(metric: str, expected: float, replications=None, *, mean=None, half_width=None,
            level: float = 0.95, tolerance: float = 0.0) -> Verdict:
    """One metric: give the replication means, or a mean and half-width computed elsewhere."""
    if replications is not None:
        mean, half_width = interval(replications, level)
    elif mean is None or half_width is None:
        raise ValueError("give the replications, or both mean and half_width")
    allowance = half_width + tolerance * abs(expected)
    gap = abs(mean - expected)
    distance = gap / half_width if half_width > 0 else (0.0 if gap == 0 else np.inf)
    return Verdict(metric, float(expected), float(mean), float(half_width), bool(gap <= allowance), distance)


def compare_all(expected, simulated: dict, *, level: float = 0.95, tolerance: float = 0.0,
                joint: bool = True) -> list[Verdict]:
    """Every metric the simulation reports that the closed form also has. expected is a result of this package
    (anything with as_dict()) or a dict; simulated maps a metric name to its replication means.

    joint: `level` holds for all metrics together (Bonferroni: each interval at 1 - (1 - level) / k). Without
    it, k metrics at 95% each flag a correct model about k times in 20."""
    exp = expected.as_dict() if hasattr(expected, "as_dict") else dict(expected)
    unknown = set(simulated) - set(exp)
    if unknown:
        raise ValueError(f"no closed form for {sorted(unknown)}; it has {sorted(exp)}")
    each = 1 - (1 - level) / len(simulated) if joint and simulated else level
    return [compare(k, exp[k], v, level=each, tolerance=tolerance) for k, v in simulated.items()]


def little(L, lam, W, *, tolerance: float = 0.02) -> bool:
    """Little's law L = lam W, as a consistency check of one simulation's own outputs (means over the same
    window). It holds for any stable system, so a miss points at how the outputs were measured."""
    return abs(L - lam * W) <= tolerance * max(abs(L), abs(lam * W))
