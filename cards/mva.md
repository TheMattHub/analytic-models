+++
name = "mva"
title = "Closed network, exact mean-value analysis"
entry = "analytic_models.networks:mva"
family = "network"
exactness = "exact"
assumptions = ["a fixed number of customers circulating", "single class", "single-server FCFS stations with exponential service, or delay (infinite-server) stations", "Markovian routing"]
outputs = ["X (throughput at the reference station)", "per-station throughput, utilisation, Q, R", "cycle time"]
status = "implemented"
test = "tests/test_networks.py"
sources = ["reiser1980", "buzen1973"]

[params]
population = "number of customers (pallets, AGVs, kanban cards, carts)"
visits = "visit ratio of each station per cycle; the reference station has 1 (`visit_ratios(routing)` computes them)"
service_times = "mean service time per visit at each station"
kinds = "'queue' (one server) or 'delay' (no queueing) per station"
think_time = "a delay outside the stations, such as transport or a terminal's think time"
+++

## Idea

By the arrival theorem, a customer arriving at a station sees the network in steady state with one customer fewer. So the residence time with n customers follows from the queue lengths with n - 1: R_k(n) = D_k (1 + Q_k(n - 1)) at a queue, D_k at a delay station, with D_k the demand per cycle. Then X(n) = n / (Z + sum R) and Q_k(n) = X(n) R_k(n). Iterating n from 1 to N is exact for product-form networks.

## Use when

- Closed loops: pallets or carriers in a line, AGVs, a kanban (CONWIP) loop, a fixed fleet. The question is throughput against the number of carriers.
- Checking a Naga model of such a loop before adding its real distributions.

## Avoid when

- A station has c > 1 servers that do queue: exact MVA then needs the load-dependent variant, which is not implemented. Modelling it as a delay station is right only when it never queues.
- Several customer classes with different routes: multi-class MVA is not implemented.

## Parameters

- **visits, service_times.** Only their product, the demand per cycle, matters.

## Checking a simulation

Compare throughput and each station's mean number Q over replications. The sum of Q equals the population exactly, so a check of every station but one is enough.

## Pitfalls

- **Throughput is per visit to the reference station.** Station k's throughput is X v_k.
- **Bottleneck bound.** X never exceeds 1 / max(D_k). If the simulation does, its service times are shorter than stated.

## Sources

Reiser and Lavenberg (1980): mean-value analysis. Buzen (1973): the convolution algorithm, used as the reference in the tests. Neither has been read yet. `tests/test_networks.py` checks against Buzen's algorithm and against the Markov chain of a network with a delay station.
