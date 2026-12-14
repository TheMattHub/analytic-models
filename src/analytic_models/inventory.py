"""Single-item inventory: the newsvendor and the periodic-review base-stock policy with backorders.

Demand is any scipy.stats frozen distribution (continuous or discrete). Expected shortages and leftovers are
computed by numerical integration or summation, so no demand family is special-cased; normal demand only gets
the familiar closed forms through the same code."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy import integrate, stats


@dataclass(frozen=True)
class Newsvendor:
    """q the order quantity; cost the expected overage plus underage cost; ratio the critical fractile
    cu/(cu+co); expected_shortage E[(D-q)+], expected_leftover E[(q-D)+]; p_no_stockout P(D <= q)."""
    q: float
    cost: float
    ratio: float
    expected_shortage: float
    expected_leftover: float
    p_no_stockout: float

    def as_dict(self):
        return asdict(self)


@dataclass(frozen=True)
class BaseStock:
    """S the order-up-to level; cost per period (holding on end-of-period stock plus backorder penalty);
    on_hand and backorders the expected end-of-period values; p_no_stockout P(no backorder at period end)."""
    S: float
    cost: float
    on_hand: float
    backorders: float
    p_no_stockout: float

    def as_dict(self):
        return asdict(self)


def _discrete(dist) -> bool:
    return hasattr(dist, "pmf")


def shortage_and_leftover(dist, q: float) -> tuple[float, float]:
    """E[(D-q)+] and E[(q-D)+] for a frozen scipy distribution."""
    mean = dist.mean()
    if _discrete(dist):
        k = np.arange(dist.support()[0], np.floor(q) + 1)  # only the values below q leave stock over
        left = float(np.sum((q - k) * dist.pmf(k)))
    else:
        lo = dist.ppf(0)
        lo = dist.ppf(1e-15) if not np.isfinite(lo) else lo
        left = integrate.quad(dist.cdf, lo, q, limit=200)[0] if q > lo else 0.0  # E[(q-D)+] = int F up to q
    # E[(D-q)+] = E[D] - q + E[(q-D)+], exact for any distribution with a finite mean
    return mean - q + left, left


def newsvendor(underage: float, overage: float, demand) -> Newsvendor:
    """Order once before demand is known. underage: cost per unit short (lost margin); overage: cost per unit
    left over. The optimal q is the smallest with P(D <= q) >= cu / (cu + co)."""
    if not (underage > 0 and overage > 0):
        raise ValueError("underage and overage costs must be positive")
    ratio = underage / (underage + overage)
    q = float(demand.ppf(ratio))
    short, left = shortage_and_leftover(demand, q)
    return Newsvendor(q=q, cost=underage * short + overage * left, ratio=ratio, expected_shortage=short,
                      expected_leftover=left, p_no_stockout=float(demand.cdf(q)))


def lead_time_demand(period_demand, lead_time: int):
    """Demand over lead_time + 1 periods (the protection interval of a base-stock policy reviewed each period),
    for normal or Poisson period demand, independent across periods."""
    if int(lead_time) != lead_time or lead_time < 0:
        raise ValueError(f"lead_time must be a non-negative integer, got {lead_time}")
    n = lead_time + 1
    name = period_demand.dist.name
    if name == "norm":
        return stats.norm(period_demand.mean() * n, period_demand.std() * np.sqrt(n))
    if name == "poisson":
        return stats.poisson(period_demand.mean() * n)
    raise ValueError(f"lead-time demand of a {name} distribution is not a closed form: pass the protection-"
                     "interval demand to base_stock_cost directly")


def base_stock_cost(S: float, holding: float, backorder: float, protection_demand) -> BaseStock:
    """Expected cost per period of order-up-to level S, with demand over the protection interval given."""
    short, left = shortage_and_leftover(protection_demand, S)
    return BaseStock(S=S, cost=holding * left + backorder * short, on_hand=left, backorders=short,
                     p_no_stockout=float(protection_demand.cdf(S)))


def base_stock(holding: float, backorder: float, period_demand, lead_time: int = 0) -> BaseStock:
    """Periodic review each period, order up to S, orders arrive lead_time periods later, unmet demand is
    backordered. Holding and backorder costs are per unit per period, charged at period end. The optimal S is
    the newsvendor fractile b / (b + h) of demand over lead_time + 1 periods."""
    if not (holding > 0 and backorder > 0):
        raise ValueError("holding and backorder costs must be positive")
    d = lead_time_demand(period_demand, lead_time)
    S = float(d.ppf(backorder / (backorder + holding)))
    return base_stock_cost(S, holding, backorder, d)
