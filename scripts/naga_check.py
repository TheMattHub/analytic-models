"""Run Naga models in configurations the closed forms cover exactly and check the results against them.

Cases that `naga verify` (Naga's own engine check) does not cover: an M/M/5 station, and an open Jackson
network with feedback and a two-server station. Exit status 1 when any metric disagrees.

    python scripts/naga_check.py            # any Python with nagasim installed; adds ../src to the path
    python scripts/naga_check.py --quick    # fewer, shorter replications

Each replication discards a warm-up; utilisations stay at or below 0.8 so the warm-up and run length needed
stay short (see the mmc card)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import analytic_models  # noqa: F401
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nagasim import api  # noqa: E402

from analytic_models import check  # noqa: E402
from analytic_models.networks import jackson  # noqa: E402
from analytic_models.queues import mmc  # noqa: E402


def exp(rate):
    return {"distribution": "Exponential", "dist_params": {"rate": rate}}


def station(name, rate, resource):
    return {"name": name, "type": "PROCESS", "params": {**exp(rate), "resource_name": resource}}


def model(blocks, links, resources, run_length, warmup, reps):
    return {"blocks": blocks, "links": [{"source": s, "target": t} for s, t in links],
            "resources": [{"name": n, "capacity": c, "discipline": "FIFO"} for n, c in resources],
            # kpi: summary frames only. A fuller log truncates on long runs, and Naga then reads the cut part
            # of the resource log as idle time.
            "simulation": {"time_limit": run_length, "warmup": warmup, "replications": reps, "log_level": "kpi"}}


def per_run(results, resource, column):
    f = results["resource_summary"]
    return f[f["Resource"] == resource].sort_values("Run")[column].astype(float).tolist()


def sojourn(results):
    return results["entity_summary"].sort_values("Run")["Avg Time"].astype(float).tolist()


def station_metrics(results, resource):
    return {"rho": [u / 100 for u in per_run(results, resource, "Usage % (snapshot)")],
            "Lq": per_run(results, resource, "Queue Length Avg"),
            "Wq": per_run(results, resource, "Time in Queue Avg (incl. waiting)")}


def case_mmc(reps, run_length, warmup):
    lam, mu, c = 4.0, 1.0, 5
    layout = model([{"name": "arrive", "type": "CREATE", "params": exp(lam)}, station("serve", mu, "Server"),
                    {"name": "leave", "type": "DISPOSE"}],
                   [("arrive", "serve"), ("serve", "leave")], [("Server", c)], run_length, warmup, reps)
    r = api.run_model(layout, seed=1)
    sims = {**station_metrics(r, "Server"), "W": sojourn(r)}
    return f"M/M/{c}, lam {lam}, mu {mu}", check.compare_all(mmc(lam, mu, c), sims)


def case_jackson(reps, run_length, warmup):
    gamma = [1.8, 0.8]
    routing = [[0.0, 0.7], [0.2, 0.0]]
    mu, servers = [3.0, 2.5], [1, 2]
    layout = model(
        [{"name": "arrive_a", "type": "CREATE", "params": exp(gamma[0])},
         {"name": "arrive_b", "type": "CREATE", "params": exp(gamma[1])},
         station("a", mu[0], "A"), station("b", mu[1], "B"),
         {"name": "after_a", "type": "DECIDE", "params": {"mode": "Chance", "probs": [routing[0][1]]}},
         {"name": "after_b", "type": "DECIDE", "params": {"mode": "Chance", "probs": [routing[1][0]]}},
         {"name": "leave", "type": "DISPOSE"}],
        # a DECIDE's links are its branches in order; the one after the last probability is the else
        [("arrive_a", "a"), ("arrive_b", "b"), ("a", "after_a"), ("after_a", "b"), ("after_a", "leave"),
         ("b", "after_b"), ("after_b", "a"), ("after_b", "leave")],
        [("A", servers[0]), ("B", servers[1])], run_length, warmup, reps)
    r = api.run_model(layout, seed=2)
    net = jackson(gamma, routing, mu, servers)
    verdicts = []
    for name, st in zip("AB", net.stations):
        for v in check.compare_all(st, station_metrics(r, name), level=1 - 0.05 / 2):  # two stations share 5%
            verdicts.append(check.Verdict(f"{name}.{v.metric}", v.expected, v.mean, v.half_width, v.agrees,
                                          v.distance))
    verdicts.append(check.compare("W", net.W, sojourn(r), level=1 - 0.05 / 7))
    return "Jackson network with feedback, stations A (1 server) and B (2 servers)", verdicts


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--quick", action="store_true")
    a = p.parse_args(argv)
    reps, run_length, warmup = (10, 5_000, 500) if a.quick else (20, 20_000, 2_000)
    ok = True
    for case in (case_mmc, case_jackson):
        title, verdicts = case(reps, run_length, warmup)
        print(f"{title}: {reps} replications of {run_length} after a warm-up of {warmup}")
        for v in verdicts:
            print("  " + v.line())
        ok &= all(v.agrees for v in verdicts)
    print("all agree" if ok else "SOME DISAGREE")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
