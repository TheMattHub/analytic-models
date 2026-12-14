+++
name = "mmcc"
title = "Erlang B loss system (M/M/c/c, M/G/c/c)"
entry = "analytic_models.queues:mmcc"
family = "queue"
exactness = "exact"
assumptions = ["Poisson arrivals", "c identical servers", "no waiting room: a blocked arrival is lost", "any service distribution with mean 1/mu"]
outputs = ["p_block", "carried", "rho"]
status = "implemented"
test = "tests/test_queues.py"
sources = ["gross2008"]

[params]
lam = "arrival rate"
mu = "1 / mean service (holding) time"
c = "number of servers, slots or units"
+++

## Idea

With no waiting room, the number busy is a birth-death chain on 0..c. Erlang B is the probability that all c are busy, which by Poisson arrivals seeing time averages is the probability that an arrival is lost. The recursion B(k) = a B(k-1) / (k + a B(k-1)) computes it for any c. The result depends on service only through its mean, so it holds for M/G/c/c as well (insensitivity).

## Use when

- Capacity with no queue: parking or docking slots, rental units, beds, trunk lines, a buffer that rejects when full.
- Checking a Naga model of a blocking station, with any service distribution.

## Avoid when

- Blocked arrivals retry: retrials raise the real arrival rate, which this model does not see.
- Arrivals are not Poisson (batches, a few big customers): insensitivity holds for service, not for arrivals.

## Parameters

- **c.** `erlang_b(a, c)` gives the blocking alone for an offered load a = lam/mu.

## Checking a simulation

Compare `p_block` with the fraction of arrivals lost, and `carried` with the time-average number busy, over replications. Service can be lognormal or deterministic in the model: if p_block moves with the service distribution at a fixed mean, the model is wrong.

## Pitfalls

- **Offered and carried load differ.** The offered load a counts the lost arrivals; the carried load a (1 - B) does not.
- **Rounding up c by the mean.** c = a gives a blocking of 21 percent at a = 10 and still 10.5 percent at a = 50, not zero.

## Sources

Gross, Shortle, Thompson and Harris (2008): Erlang B and insensitivity. Not read yet; the formula is checked against the factorial form and the loss chain in `tests/test_queues.py`.
