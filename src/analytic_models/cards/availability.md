+++
name = "availability"
title = "Steady-state availability and system structures"
entry = "analytic_models.reliability:availability"
family = "reliability"
exactness = "exact"
assumptions = ["alternating up and repair times, any distributions with these means", "for systems: units independent, each with its own repair"]
outputs = ["availability", "series", "parallel", "k_out_of_n"]
status = "implemented"
test = "tests/test_reliability.py"
sources = ["barlow1996"]

[params]
mtbf = "mean time between failures (mean up time)"
mttr = "mean time to repair (mean down time)"
+++

## Idea

A unit that alternates between up and repair is up a long-run fraction MTBF / (MTBF + MTTR) of the time, whatever the two distributions (renewal-reward). Independent units combine by probability: `series(units)` is the product, `parallel(units)` one minus the product of unavailabilities, `k_out_of_n(k, n, a)` a binomial tail.

## Use when

- A machine's breakdowns in a Naga model: the long-run fraction of time up, against the model's.
- Sizing redundancy: how many spare units give a target availability.

## Avoid when

- Units share a repair crew: they are no longer independent, and the system is a queue of failed units (machine-repairman model, not implemented).
- Failures depend on load or age in a way the mean does not capture over the horizon asked.

## Parameters

- **mtbf, mttr.** Means only; `weibull(shape, scale).mean` gives the MTBF of a Weibull life.

## Checking a simulation

Compare the fraction of time up over replications. Use a long run: a replication with few failures gives a wide interval.

## Pitfalls

- **Availability is not reliability.** Availability is the fraction of time up; reliability is the probability of no failure up to a time (see `weibull`).
- **Operating-time MTBF.** If a machine cannot fail while idle, its MTBF in calendar time is longer.

## Sources

Barlow and Proschan (1996 reprint): availability and system structures. Not read yet. `tests/test_reliability.py` checks the structures against enumeration of states and availability against a seeded alternating-renewal simulation.
