import json

import pytest

from analytic_models import cli
from analytic_models.queues import mmc


def run(capsys, *argv):
    code = cli.main(list(argv))
    out = capsys.readouterr()
    return code, out.out, out.err


def test_list_and_card(capsys):
    code, out, _ = run(capsys, "list")
    assert code == 0 and "mmc" in out and "jackson" in out
    code, out, _ = run(capsys, "card", "mmc")
    assert code == 0 and out.startswith("+++")
    code, _, err = run(capsys, "card", "mmcc_typo")
    assert code == 1 and "did you mean" in err


def test_eval_numbers_lists_and_distributions(capsys):
    code, out, _ = run(capsys, "eval", "mmc", "lam=4", "mu=1.5", "c=3")
    assert code == 0 and json.loads(out)["Wq"] == pytest.approx(mmc(4, 1.5, 3).Wq)
    code, out, _ = run(capsys, "eval", "jackson", "arrivals=[1,0.5]", "routing=[[0,0.7],[0.2,0]]", "mu=[3,2.5]",
                       "servers=[1,2]")
    assert code == 0 and len(json.loads(out)["stations"]) == 2
    code, out, _ = run(capsys, "eval", "newsvendor", "underage=3", "overage=1", "demand=norm:100,20")
    assert code == 0 and json.loads(out)["ratio"] == 0.75


def test_eval_reports_bad_input(capsys):
    code, _, err = run(capsys, "eval", "mmc", "lam=3", "mu=1", "c=3")
    assert code == 1 and "unstable" in err
    code, _, err = run(capsys, "eval", "mmc", "lam")
    assert code == 2
