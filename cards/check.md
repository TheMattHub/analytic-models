+++
name = "check"
title = "Check simulation results against a closed form"
entry = "analytic_models.check:compare_all"
family = "check"
exactness = "statistical"
assumptions = ["independent replications", "warm-up removed from each", "the simulated configuration meets the closed form's assumptions"]
outputs = ["one verdict per metric: expected, mean, half-width, agrees, distance in half-widths"]
status = "implemented"
test = "tests/test_check.py"
sources = ["law2015"]

[params]
expected = "a result of this package, or a dict of metric to value"
simulated = "metric name to the list of replication means"
level = "confidence level for all metrics together"
tolerance = "relative allowance added to the half-width, for an approximate closed form"
joint = "True: Bonferroni over the metrics, so `level` holds jointly"
+++

## Idea

Each replication gives one mean per metric. Their Student-t interval contains the true steady-state mean at the stated level. The closed form agrees when it lies inside, widened by `tolerance` times its value for an approximation. Several metrics at once share the error rate (Bonferroni), or a correct model would be flagged about k times in 20. `compare` checks one metric, and `interval` gives the mean and half-width. `little(L, lam, W)` checks one simulation's outputs against each other.

## Use when

- Validating a Naga model: run it in a configuration the closed form covers exactly, then switch to the real distributions.
- Regression tests of a simulator: a seeded check of a known configuration.

## Avoid when

- The configuration is outside the closed form's assumptions. A miss then proves nothing, and a match proves little.

## Parameters

- **level.** 0.95 by default. A disagreement at 0.99 is stronger evidence.
- **tolerance.** 0 for exact closed forms; about 0.1 for `ggc`, a judgement until its error is measured.

## Checking a simulation

This is the check. A disagreement has four usual causes, in order of likelihood: a warm-up too short (the run started empty at high load), a run too short or replications too few, time units mixed, and only then a modelling error.

## Pitfalls

- **Replications must be independent.** Batches of one long run are correlated unless the batches are long.
- **A wide interval agrees with everything.** Look at the half-width before calling a match evidence.

## Sources

Law (2015): replication-based intervals, warm-up and multiple comparisons. Not read yet. `tests/test_check.py` checks the interval, the verdicts and the Bonferroni level.
