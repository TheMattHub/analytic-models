"""The model registry, read from the cards: each ``cards/<name>.md`` starts with a TOML block between ``+++``
lines, so a model's scope and its prose live in one file (the layout of uncertainty-opt and metaheuristics).

The fields differ from those libraries: a closed form is judged by the assumptions it needs and whether it is
exact under them, not by what an optimisation method gives. ``tests/test_cards.py`` enforces the vocabularies."""
from __future__ import annotations

import importlib
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARDS = ROOT / "cards"

FAMILIES = {"queue", "network", "inventory", "reliability", "check"}
EXACTNESS = {"exact", "approximation", "statistical"}  # statistical: the check, a test on replications
STATUS = {"implemented", "planned"}
SECTIONS = ("Idea", "Use when", "Avoid when", "Parameters", "Checking a simulation", "Pitfalls", "Sources")


@dataclass
class Card:
    name: str
    title: str
    entry: str  # "module:function"; empty for a planned model
    family: str
    exactness: str
    assumptions: list[str]
    outputs: list[str]
    status: str
    test: str  # the test file that checks it, relative to the repository
    sources: list[str]
    params: dict = field(default_factory=dict)
    path: Path | None = None
    body: str = ""

    def load(self):
        module, func = self.entry.split(":")
        return getattr(importlib.import_module(module), func)

    def sections(self) -> list[str]:
        return [line[3:].strip() for line in self.body.splitlines() if line.startswith("## ")]


def parse(path: Path) -> Card:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")  # a Windows checkout may convert to CRLF
    if not text.startswith("+++\n"):
        raise ValueError(f"{path.name}: a card starts with a +++ TOML block")
    head, _, body = text[4:].partition("\n+++\n")
    return Card(**tomllib.loads(head), path=path, body=body)


def cards() -> dict[str, Card]:
    if not CARDS.is_dir():
        # cards/ lives beside src/, so it ships with a clone, not a wheel (like uncertainty-opt)
        raise FileNotFoundError(f"no cards at {CARDS}: install from a clone with `pip install -e <clone>`")
    return {c.name: c for c in (parse(p) for p in sorted(CARDS.glob("*.md")))}
