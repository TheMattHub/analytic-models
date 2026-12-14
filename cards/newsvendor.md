+++
name = "newsvendor"
title = "Newsvendor (one order before demand)"
entry = "analytic_models.inventory:newsvendor"
family = "inventory"
exactness = "exact"
assumptions = ["one order placed before demand is known", "linear costs per unit short and per unit left over", "demand from a known distribution"]
outputs = ["q", "cost", "ratio", "expected_shortage", "expected_leftover", "p_no_stockout"]
status = "implemented"
test = "tests/test_inventory.py"
sources = ["arrow1951", "zipkin2000"]

[params]
underage = "cost per unit of demand not met (lost margin)"
overage = "cost per unit left over (purchase cost minus salvage)"
demand = "a frozen scipy.stats distribution, continuous or discrete"
+++

## Idea

The optimal order is the critical fractile of demand: the smallest q with P(D <= q) >= cu / (cu + co). The expected leftover is the integral of the demand CDF up to q, and the expected shortage follows from it and the mean, for any distribution. `shortage_and_leftover(demand, q)` gives both at any q.

## Use when

- Seasonal or perishable buys, a capacity reservation made once, a spare-parts buy at the end of a production run.
- A sanity check of a stochastic programme: uncertainty-opt's newsvendor problem has this optimum.

## Avoid when

- Orders repeat and stock carries over: use `base_stock`.
- Costs are not linear (volume discounts, fixed order cost).

## Parameters

- **demand.** Any frozen scipy.stats distribution, for example `stats.norm(100, 20)` or `stats.poisson(30)`; on the command line, `demand=norm:100,20`.

## Checking a simulation

Simulate many demand draws at the q returned and compare the mean cost, shortage and leftover over replications.

## Pitfalls

- **Normal demand can be negative.** With a coefficient of variation above about 0.3, use a gamma or lognormal.
- **The cost ratio uses unit costs.** Underage is the margin lost, not the price.

## Sources

Arrow, Harris and Marschak (1951): optimal inventory policy. Zipkin (2000): the textbook treatment. Neither has been read yet. `tests/test_inventory.py` checks the normal closed form and the Poisson optimum by brute force.
