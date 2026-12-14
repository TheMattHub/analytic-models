# Contributing

analytic-models holds closed forms that a simulation model can be checked against, and the check itself.
A contribution is welcome when it adds such a closed form or makes an existing one more correct or clearer.

## What gets merged

- A closed form with its card in `src/analytic_models/cards/`. The card states the assumptions it needs,
  whether it is exact or an approximation, and how to check a simulation against it.
- A test against an exact, independent reference: a numerically solved Markov chain, enumeration, brute
  force, or a second algorithm. A test that restates the formula proves nothing. A seeded simulation can
  follow as a second check, marked `slow`.
- A fix shown on the real code path: the call, the inputs, the wrong output and the right one.

## What gets declined

- Approximations without a stated error, or a card that does not say they are approximations.
- New runtime dependencies beyond numpy and scipy: simulators and optimisers import this package, so it
  stays light.
- Simulation or optimisation code: this package computes closed forms and compares; it does not simulate.

## How

```sh
pip install -e . pytest
pytest -q                 # every test, a few seconds
```

Keep one concern per pull request, and write its title as a release-note line ("mva: load-dependent
stations", not "update networks.py"). References go in `references/bib/analytic.bib`, checked against
Crossref; a card says whether a source has been read.
