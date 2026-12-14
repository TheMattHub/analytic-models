"""Every card is complete, uses the fixed vocabularies and cites only known references; an implemented card's
entry point exists and its test file calls it, a planned card has no entry."""
import re
from pathlib import Path

import pytest

from analytic_models import registry as R

ROOT = Path(__file__).resolve().parents[1]
CARDS = list(R.cards().values())


def bib_keys() -> list[str]:
    keys = []
    for f in (ROOT / "references" / "bib").glob("*.bib"):
        keys += re.findall(r"@\w+\{([^,\s]+),", f.read_text(encoding="utf-8"))
    return keys


def test_there_are_cards():
    assert any(c.status == "implemented" for c in CARDS)


@pytest.mark.parametrize("card", CARDS, ids=lambda c: c.name)
def test_card(card):
    assert card.path.stem == card.name
    assert card.family in R.FAMILIES and card.exactness in R.EXACTNESS and card.status in R.STATUS
    assert card.assumptions and card.outputs
    assert tuple(card.sections()) == R.SECTIONS, card.sections()
    missing = set(card.sources) - set(bib_keys())
    assert not missing, f"sources not in references/bib: {missing}"
    if card.status == "implemented":
        fn = card.load()
        assert callable(fn)
        test = ROOT / card.test
        assert test.exists(), f"{card.test} missing"
        assert re.search(rf"\b{fn.__name__}\(", test.read_text(encoding="utf-8")), f"{card.test} never calls it"
    else:
        assert card.entry == "", "a planned model has no entry point yet"


def test_every_public_function_has_a_card():
    """A closed form without a card is invisible to `amod list`, so agents would not find it."""
    import inspect

    from analytic_models import inventory, networks, queues, reliability
    carded = {c.entry.split(":")[1] for c in CARDS if c.entry} | {
        # helpers documented on another card: erlang_b and erlang_c on mmc and erlang_b's card, mm1 on mmc,
        # traffic and visit_ratios on jackson and mva, series/parallel/k_out_of_n on availability,
        # lead_time_demand and base_stock_cost on base_stock, shortage_and_leftover on newsvendor
        "erlang_b", "erlang_c", "mm1", "traffic", "visit_ratios", "series", "parallel", "k_out_of_n",
        "lead_time_demand", "base_stock_cost", "shortage_and_leftover"}
    public = {n for m in (queues, networks, inventory, reliability)
              for n, f in inspect.getmembers(m, inspect.isfunction)
              if f.__module__ == m.__name__ and not n.startswith("_")}
    assert public <= carded, public - carded


def test_bib_keys_unique():
    keys = bib_keys()
    assert len(keys) == len(set(keys))


def test_every_bib_entry_is_cited():
    cited = {s for c in CARDS for s in c.sources}
    assert set(bib_keys()) <= cited, set(bib_keys()) - cited
