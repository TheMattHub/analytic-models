+++
name = "mmc"
title = "M/M/c queue (Erlang C)"
entry = "analytic_models.queues:mmc"
family = "queue"
exactness = "exact"
assumptions = ["Poisson arrivals", "exponential service", "c identical servers", "FCFS", "infinite waiting room", "lam < c mu"]
outputs = ["rho", "L", "Lq", "W", "Wq", "p_wait"]
status = "implemented"
test = "tests/test_queues.py"
sources = ["gross2008", "little1961"]

[params]
lam = "arrival rate"
mu = "service rate of one server, in the same time unit"
c = "number of servers (1 gives M/M/1; `mm1(lam, mu)` is the same)"
+++

## Idea

The number in system is a birth-death chain with birth rate lam and death rate min(n, c) mu. Its stationary law gives the probability of waiting, Erlang C, and from it Lq = C a / (c - a) with a = lam/mu. Little's law gives the rest: Wq = Lq/lam, W = Wq + 1/mu, L = lam W. Erlang C is computed from the Erlang B recursion, which stays finite for thousands of servers, where the factorial form overflows past about 170.

## Use when

- A Naga model has a station that can be set to Poisson arrivals and exponential service. Run that configuration and compare before trusting the model's real distributions.
- A first staffing estimate: how many servers keep the wait probability or the mean wait below a target.
- A bound or known value in a verified-opt case where a stage behaves as a pool of identical servers.

## Avoid when

- Service or arrivals are far from exponential: use `ggc` (an approximation) or `mg1` (exact for one server).
- Arrivals give up or are blocked: use `mmcc` for loss, nothing here for abandonment yet (Erlang A is not implemented).
- The load changes over the day: a steady-state formula averages over peaks the system really feels.

## Parameters

- **lam, mu.** Rates, not times: mu is 1 / mean service time.
- **c.** A positive integer. lam/(c mu) at or above 1 raises ValueError, since no steady state exists.

## Checking a simulation

Set the model to exponential service and Poisson arrivals at a utilisation of 0.7 to 0.8. Above that the warm-up and the run length needed grow fast, and a miss says more about the run than the model. Discard a warm-up, run 10 to 30 independent replications, and pass each replication's mean Wq, W, Lq or L to `check.compare_all(mmc(...), {...})`. Wq is the most sensitive metric: it is wrong when the queue discipline or the server count is wrong, while W hides it behind the service time.

## Pitfalls

- **Time units.** Mixing per-hour arrivals and per-minute service is the commonest miss.
- **Near saturation.** At rho = 0.95, Wq is 19 service times for M/M/1 and changes by a factor of 2 between rho 0.95 and 0.975. A small error in a rate becomes a large error in the wait.
- **p_wait is P(Wq > 0)**, the probability of finding all servers busy, not of waiting longer than a target.

## Sources

Gross, Shortle, Thompson and Harris (2008): Erlang B and C and the birth-death derivation. Little (1961): L = lam W. Neither has been read yet; the formulas are checked against the stationary law of the birth-death chain in `tests/test_queues.py`.
