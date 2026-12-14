+++
name = "mg1"
title = "M/G/1 queue (Pollaczek-Khinchine)"
entry = "analytic_models.queues:mg1"
family = "queue"
exactness = "exact"
assumptions = ["Poisson arrivals", "one server", "any service distribution with finite variance", "FCFS", "lam E[S] < 1"]
outputs = ["rho", "L", "Lq", "W", "Wq", "p_wait"]
status = "implemented"
test = "tests/test_queues.py"
sources = ["gross2008"]

[params]
lam = "arrival rate"
mean_service = "mean service time E[S]"
scv_service = "squared coefficient of variation of service, Var[S] / E[S]^2: 1 exponential, 0 deterministic"
+++

## Idea

The mean wait depends on service only through its first two moments: Wq = lam E[S^2] / (2 (1 - rho)), with E[S^2] = (1 + scv) E[S]^2. Variability costs as much as load: deterministic service halves the M/M/1 queue, and scv = 3 doubles it.

## Use when

- A single machine or operator with Poisson-like arrivals and measured service times: the formula takes the measured mean and variance.
- Checking a Naga station with a lognormal, triangular or deterministic service time, where `mmc` would not apply.

## Avoid when

- More than one server: use `ggc`, an approximation.
- Arrivals are scheduled or smoothed (scv of interarrivals well below 1): use `ggc` with scv_arrival.

## Parameters

- **scv_service.** Estimate it from data as variance / mean^2. For a triangular(a, m, b) or a lognormal, compute it from the parameters.

## Checking a simulation

Use a service distribution with a known scv. Compare Wq over replications. A model that queues correctly with exponential service but misses here has a service-time sampling error, for example a wrong lognormal parameterisation (mean and sigma of the log, not of the time).

## Pitfalls

- **Lognormal parameters.** numpy's lognormal takes the mean and sigma of the logarithm. For mean m and scv v, sigma^2 = ln(1 + v) and mu = ln m - sigma^2 / 2.
- **p_wait = rho** here, the probability the server is busy.

## Sources

Gross, Shortle, Thompson and Harris (2008): the Pollaczek-Khinchine formula. Not read yet. `tests/test_queues.py` checks the reduction to M/M/1, the M/D/1 halving, and a seeded Lindley-recursion simulation with lognormal service.
