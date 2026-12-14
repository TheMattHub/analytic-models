# analytic-models

Closed-form models of queues, queueing networks, inventory and reliability, with a scoping card per model and
a check of simulation results against them.

The main use is to validate a simulation model. Run it in a configuration the closed form covers exactly, such
as exponential service at an M/M/c station or a Jackson network. `check.compare_all` then says whether each
simulated metric agrees with the formula within its confidence interval. Only after that does the model get
its real distributions. The same formulas give quick estimates and reference policies: Erlang C for staffing,
base stock for a stocked item, availability for redundancy.

Naga, verified-opt and the DynaPlex pilot can all use it, so it depends on numpy and scipy only and imports
none of them.

## Install

From a clone, editable, because `cards/` lives beside `src/`:

```sh
git clone https://github.com/TheMattHub/analytic-models
uv pip install -e analytic-models   # or: pip install -e analytic-models
```

## Use

```sh
amod list                                  # every model: family, exact or approximation, status
amod card mmc                              # the card: assumptions, when to use it, pitfalls, sources
amod eval mmc lam=4 mu=1.5 c=3             # the means as JSON
amod eval jackson arrivals=[1,0.5] routing=[[0,0.7],[0.2,0]] mu=[3,2.5] servers=[1,2]
amod eval newsvendor underage=3 overage=1 demand=norm:100,20
```

From Python:

```python
from analytic_models import check
from analytic_models.queues import mmc

# one mean per replication, warm-up removed, from the simulation
sim = {"Wq": [...], "L": [...]}
for v in check.compare_all(mmc(4.0, 1.5, 3), sim):
    print(v.line())
```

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
pipeline, and availability with Weibull lives. `uv run pytest` runs everything in a few seconds.

`scripts/naga_check.py` runs Naga models in cases its own `naga verify` does not cover: an M/M/5 station, and
a Jackson network with feedback and a two-server station. It needs a Python with nagasim and takes about 90 s.
On nagasim 0.23.0 (2026-12-14), all 11 metrics agreed over 20 replications of 20 000 time units:
utilisation, Lq, Wq and W of the station, per-station utilisation, Lq and Wq, and the network's W. Every
distance was within 0.42 half-widths.

The references in `references/bib` were checked against Crossref but not read; each card says so.
