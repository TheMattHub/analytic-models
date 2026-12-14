# Security

analytic-models computes closed forms from numbers it is given. It reads no files except its own cards,
opens no network connection, starts no process and evaluates no user expressions. The command line parses
numbers, JSON lists and `name:args` distribution specs, and looks up the distribution name in scipy.stats
only.

The risk is a wrong number, not an attack: a closed form applied outside its assumptions, or a check
that agrees because its interval is wide. Each card states the assumptions, and the check reports the
half-width beside its verdict.

To report a vulnerability, use GitHub's private vulnerability reporting on this repository ("Report a
vulnerability" under Security). Please do not open a public issue for it.
