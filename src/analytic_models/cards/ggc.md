+++
name = "ggc"
title = "G/G/c queue (Allen-Cunneen approximation)"
entry = "analytic_models.queues:ggc"
family = "queue"
exactness = "approximation"
assumptions = ["renewal arrivals", "c identical servers", "any service distribution", "FCFS", "lam < c mu"]
outputs = ["rho", "L", "Lq", "W", "Wq", "p_wait"]
status = "implemented"
test = "tests/test_queues.py"
sources = ["kingman1961", "whitt1993"]

[params]
lam = "arrival rate"
mu = "service rate of one server"
c = "number of servers"
scv_arrival = "squared coefficient of variation of interarrival times (1 for Poisson)"
scv_service = "squared coefficient of variation of service times"
+++

## Idea

Scale the M/M/c wait by the average variability: Wq ≈ Wq(M/M/c) (ca2 + cs2) / 2. For one server this is Kingman's heavy-traffic formula. It is exact for M/M/c and, with Poisson arrivals and one server, equal to Pollaczek-Khinchine; elsewhere it is an approximation.

## Use when

- Multi-server stations with measured, non-exponential times: a quick estimate, or a sanity check of a simulation within a stated tolerance.
- Comparing designs, where the approximation's error mostly cancels.

## Avoid when

- The exact answer exists: `mmc` or `mg1`.
- Light load with very regular arrivals, or very skewed service: the error grows (Whitt 1993 reports errors of tens of percent in some regimes; not checked here).

## Parameters

- **scv_arrival, scv_service.** From data: variance / mean^2 of interarrival and service times.

## Checking a simulation

Use `check.compare_all(ggc(...), sims, tolerance=0.1)` or wider: the closed form is an approximation, so a miss inside the tolerance is not a model error. Prefer an exact configuration (`mmc`, `mg1`) for the decisive check, and this one to see that the real distributions give plausible numbers.

## Pitfalls

- **p_wait is the M/M/c value**, not corrected for variability.
- **The tolerance is a judgement.** This package has not measured the approximation's error; Whitt (1993) did.

## Sources

Kingman (1961): the single-server heavy-traffic approximation. Whitt (1993): approximations for GI/G/m and their accuracy. Neither has been read yet. `tests/test_queues.py` checks only the exact reductions.
