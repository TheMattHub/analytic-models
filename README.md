# analytic-models

Closed-form models of queues, queueing networks, inventory and reliability, with a scoping card per model and
a check of simulation results against them.

The main use is to validate a simulation model. Run it in a configuration the closed form covers exactly, such
as exponential service at an M/M/c station or a Jackson network. `check.compare_all` then says whether each
simulated metric agrees with the formula within its confidence interval. Only after that does the model get
its real distributions. The same formulas give quick estimates and reference policies: Erlang C for staffing,
base stock for a stocked item, availability for redundancy.

Simulators and optimisers import it, so it depends on numpy and scipy only. The
[Naga](https://github.com/TheMattHub/naga) simulation engine is the first user.

## Install

```sh
pip install analytic-models
```

## Use

Every model has a card: the assumptions it needs, when to use it and when not, how to check a simulation
against it, pitfalls and sources.

```text
$ amod list
availability   reliability  exact          implemented  Steady-state availability and system structures
base_stock     inventory    exact          implemented  Periodic-review base-stock policy with backorders
check          check        statistical    implemented  Check simulation results against a closed form
ggc            queue        approximation  implemented  G/G/c queue (Allen-Cunneen approximation)
jackson        network      exact          implemented  Open Jackson network
mg1            queue        exact          implemented  M/G/1 queue (Pollaczek-Khinchine)
mmc            queue        exact          implemented  M/M/c queue (Erlang C)
mmcc           queue        exact          implemented  Erlang B loss system (M/M/c/c, M/G/c/c)
mva            network      exact          implemented  Closed network, exact mean-value analysis
newsvendor     inventory    exact          implemented  Newsvendor (one order before demand)
weibull        reliability  exact          implemented  Weibull lifetime

$ amod eval mmc lam=4 mu=1.5 c=3
{
  "rho": 0.8888888888888888,
  "L": 9.046728971962613,
  "Lq": 6.380062305295947,
  "W": 2.2616822429906533,
  "Wq": 1.5950155763239868,
  "p_wait": 0.7975077881619939
}
```

`amod card mmc` prints a card. Arguments are numbers, JSON lists, or a scipy.stats distribution as
`name:args`:

```sh
amod eval jackson arrivals=[1,0.5] routing=[[0,0.7],[0.2,0]] mu=[3,2.5] servers=[1,2]
amod eval newsvendor underage=3 overage=1 demand=norm:100,20
```

To check a simulation, pass one mean per replication, warm-up removed, for each metric:

```python
from analytic_models import check
from analytic_models.queues import mmc

sim = {"Wq": [...], "Lq": [...]}            # from your simulation's replications
for v in check.compare_all(mmc(4.0, 1.5, 3), sim):
    print(v.line())
```

Each line gives the closed form, the simulated mean and half-width, and whether they agree. The level holds
for all metrics together.

## Models

| Card | Family | Exact? | What it gives |
| --- | --- | --- | --- |
| `mmc` | queue | exact | M/M/c means through Erlang C |
| `mmcc` | queue | exact | Erlang B loss, any service distribution |
| `mg1` | queue | exact | M/G/1 through Pollaczek-Khinchine |
| `ggc` | queue | approximation | G/G/c, Allen-Cunneen |
| `jackson` | network | exact | open Jackson networks |
| `mva` | network | exact | closed networks of single-server and delay stations |
| `newsvendor` | inventory | exact | critical fractile, expected cost |
| `base_stock` | inventory | exact | periodic review, backorders, lead time |
| `availability` | reliability | exact | MTBF / (MTBF + MTTR); series, parallel, k-out-of-n |
| `weibull` | reliability | exact | mean life, reliability, hazard |
| `check` | check | statistical | simulation against a closed form, Bonferroni over metrics |

Not implemented yet: multi-server stations in closed networks (load-dependent MVA), multi-class networks,
Erlang A (abandonment), (s, S) and lost-sales inventory, shared repair crews.

## How it is tested

Each formula is checked against an exact, independent reference:

- M/M/c against the stationary law of its birth-death chain;
- Jackson networks and closed networks against their numerically solved Markov chains;
- mean-value analysis against Buzen's algorithm;
- inventory models against brute force;
- system structures against enumeration of states.

Seeded simulations follow as a second check. They cover M/G/1 with lognormal service, base stock with an order
pipeline, and availability with Weibull lives. `pytest -q` runs everything in a few seconds.

`scripts/naga_check.py` runs real Naga models: an M/M/5 station, and a Jackson network with feedback and a
two-server station. It needs nagasim installed and takes about 90 s.
On nagasim 0.23.0 (2026-12-14), all 11 metrics agreed over 20 replications of 20 000 time units:
utilisation, Lq, Wq and W of the station, per-station utilisation, Lq and Wq, and the network's W. Every
distance was within 0.42 half-widths.

The references in `references/bib` were checked against Crossref but not read; each card says so.

## Licence

Apache-2.0; see `LICENSE` and `NOTICE`. Contributions: `CONTRIBUTING.md`.
