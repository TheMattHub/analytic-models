+++
name = "weibull"
title = "Weibull lifetime"
entry = "analytic_models.reliability:weibull"
family = "reliability"
exactness = "exact"
assumptions = ["lifetime is Weibull with the given shape and scale"]
outputs = ["mean", "reliability", "hazard"]
status = "implemented"
test = "tests/test_reliability.py"
sources = ["barlow1996"]

[params]
shape = "beta: below 1 early failures, 1 exponential, above 1 wear-out"
scale = "eta: the life by which 63.2 percent have failed"
t = "time at which reliability and hazard are given"
+++

## Idea

R(t) = exp(-(t / eta)^beta), the mean life is eta Gamma(1 + 1/beta), and the hazard is (beta / eta)(t / eta)^(beta - 1). The shape says whether failures come early, at random, or with age.

## Use when

- Failure data fitted to a Weibull, turned into the MTBF a simulation or `availability` needs.
- Preventive maintenance questions: a rising hazard (beta above 1) is the case where replacing before failure can pay.

## Avoid when

- Repairs do not restore the unit to as-new: the lifetime law then changes after each repair.

## Parameters

- **shape, scale.** From a fit to failure times; scipy.stats.weibull_min.fit gives them (shape c, scale).

## Checking a simulation

Compare the mean of simulated lifetimes, or the fraction surviving to t, over replications.

## Pitfalls

- **numpy's weibull has scale 1.** Multiply by eta.
- **Shape near 1 with few data points** cannot be told apart from exponential.

## Sources

Barlow and Proschan (1996 reprint). Not read yet. `tests/test_reliability.py` checks the mean against the integral of R(t) and the hazard against the density.
