"""`amod`: list the closed forms, read a card, or evaluate one with key=value arguments.

    amod eval mmc lam=4 mu=1.5 c=3
    amod eval jackson arrivals=[1,0.5] routing=[[0,0.7],[0.2,0]] mu=[3,2.5] servers=[1,2]
    amod eval newsvendor underage=3 overage=1 demand=norm:100,20

A value is a number, a JSON list, or a scipy.stats distribution as name:arg,arg (norm:100,20; poisson:6)."""
from __future__ import annotations

import argparse
import dataclasses
import difflib
import json
import sys

import numpy as np

from . import registry


def value(text: str):
    if ":" in text and text.split(":", 1)[0].isidentifier():
        from scipy import stats
        name, args = text.split(":", 1)
        dist = getattr(stats, name, None)
        if dist is None or not hasattr(dist, "rvs"):
            raise ValueError(f"{name!r} is not a scipy.stats distribution")
        return dist(*(float(x) for x in args.split(",")))
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text  # a word, such as a station kind


def plain(x):
    """A result as JSON-ready values."""
    if dataclasses.is_dataclass(x):
        return {f.name: plain(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


def find(name: str):
    cards = registry.cards()
    if name not in cards:
        close = difflib.get_close_matches(name, cards, n=3)
        print(f"no card {name!r}" + (f"; did you mean {', '.join(close)}?" if close else ""), file=sys.stderr)
        return None
    return cards[name]


def cmd_list(a) -> int:
    for c in registry.cards().values():
        if a.family and c.family != a.family:
            continue
        print(f"{c.name:14} {c.family:12} {c.exactness:14} {c.status:12} {c.title}")
    return 0


def cmd_card(a) -> int:
    c = find(a.name)
    if c is None:
        return 1
    sys.stdout.write(c.path.read_text(encoding="utf-8"))
    return 0


def cmd_eval(a) -> int:
    c = find(a.name)
    if c is None:
        return 1
    if c.status != "implemented":
        print(f"{a.name} is planned, not implemented", file=sys.stderr)
        return 1
    kwargs = {}
    for item in a.args:
        key, sep, text = item.partition("=")
        if not sep:
            print(f"arguments are key=value, got {item!r}", file=sys.stderr)
            return 2
        kwargs[key] = value(text)
    try:
        result = c.load()(**kwargs)
    except (TypeError, ValueError) as e:
        print(f"{a.name}: {e}", file=sys.stderr)
        return 1
    print(json.dumps(plain(result), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="amod", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the closed forms, their family and whether each is exact")
    s.add_argument("--family", choices=sorted(registry.FAMILIES))
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("card", help="print a model's card")
    s.add_argument("name")
    s.set_defaults(fn=cmd_card)
    s = sub.add_parser("eval", help="evaluate a closed form: amod eval NAME key=value ...")
    s.add_argument("name")
    s.add_argument("args", nargs="*")
    s.set_defaults(fn=cmd_eval)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
