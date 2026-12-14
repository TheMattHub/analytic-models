"""Independent references for the tests: the stationary law of a finite continuous-time Markov chain, solved
numerically from its generator. It assumes nothing about product form, so it checks the closed forms rather
than restating them."""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve


def stationary(states, transitions):
    """states: a list of hashable states; transitions(state) yields (next_state, rate). Returns {state: prob}.
    A transition to a state outside the list is dropped (truncation)."""
    index = {s: i for i, s in enumerate(states)}
    rows, cols, vals = [], [], []
    for s in states:
        i = index[s]
        out = 0.0
        for t, rate in transitions(s):
            if rate > 0 and t in index:
                rows.append(i), cols.append(index[t]), vals.append(rate)
                out += rate
        rows.append(i), cols.append(i), vals.append(-out)
    n = len(states)
    q = sparse.csr_matrix((vals, (rows, cols)), shape=(n, n)).T.tolil()
    q[0, :] = 1  # replace one balance equation with sum(pi) = 1
    b = np.zeros(n)
    b[0] = 1
    pi = spsolve(q.tocsr(), b)
    return dict(zip(states, pi))
