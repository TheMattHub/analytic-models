+++
name = "jackson"
title = "Open Jackson network"
entry = "analytic_models.networks:jackson"
family = "network"
exactness = "exact"
assumptions = ["Poisson external arrivals", "exponential service at each station", "Markovian routing (independent of the past)", "FCFS", "every customer eventually leaves", "each station stable"]
outputs = ["lam per station", "per-station rho, L, Lq, W, Wq, p_wait", "L in the network", "W in the network"]
status = "implemented"
test = "tests/test_networks.py"
sources = ["jackson1957", "jackson1963"]

[params]
arrivals = "external arrival rate at each station"
routing = "routing[i][j]: probability that a customer leaving i goes to j; rows sum to at most 1, the rest leaves"
mu = "service rate per server at each station"
servers = "servers at each station (default 1 each)"
+++

## Idea

Solve the traffic equations lam = arrivals + routing' lam for each station's total arrival rate. The joint law of the queue lengths is then the product of independent M/M/c laws at those rates (product form), so each station is an `mmc`. The mean time in the network follows from Little's law over the external arrival rate. `traffic(arrivals, routing)` returns the rates alone.

## Use when

- A Naga model of a job shop, a multi-stage line with rework, or a hospital flow can be set to exponential times. Then every station's mean is known exactly.
- A first estimate of bottlenecks: the station with the highest rho.

## Avoid when

- Finite buffers or blocking between stations: the product form breaks.
- Routing depends on the customer's type or history (deterministic routes per product): use one class per route in a simulation, or a multi-class network (not implemented).
- Batches, setups or non-exponential times: approximations (decomposition methods) exist but are not implemented.

## Parameters

- **routing.** A row summing to 1 means nobody leaves from that station. If no customer can ever leave, the call raises.

## Checking a simulation

Compare each station's Wq and the network W over replications. A station that matches with routing alone but misses with feedback usually has a routing probability applied at the wrong point, for example before rather than after service.

## Pitfalls

- **Arrival streams inside the network are not Poisson** with feedback, yet the stations behave as M/M/c. The theorem says so; do not "fix" the model to make internal streams Poisson.
- **An unstable station** raises with its index.

## Sources

Jackson (1957, 1963): networks of waiting lines and job-shop-like systems. Not read yet. `tests/test_networks.py` checks the result against the numerically solved Markov chain of a two-station network with feedback and two servers at one station.
