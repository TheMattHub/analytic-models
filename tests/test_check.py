import numpy as np
import pytest
from scipy import stats

from analytic_models import check
from analytic_models.queues import mmc


def test_interval():
    x = [9.0, 10.0, 11.0, 10.0]
    mean, half = check.interval(x)
    assert mean == 10.0
    assert half == pytest.approx(stats.t.ppf(0.975, 3) * np.std(x, ddof=1) / 2)
    with pytest.raises(ValueError):
        check.interval([1.0])


def test_compare_inside_outside_and_tolerance():
    assert check.compare("W", 10.5, mean=10.0, half_width=1.0).agrees
    out = check.compare("W", 12.0, mean=10.0, half_width=1.0)
    assert not out.agrees and out.distance == pytest.approx(2.0) and "DISAGREES" in out.line()
    assert check.compare("W", 12.0, mean=10.0, half_width=1.0, tolerance=0.1).agrees


def test_compare_all_takes_a_result_and_refuses_unknown_metrics():
    m = mmc(4.0, 1.5, 3)
    v = check.compare_all(m, {"Wq": [m.Wq * 0.98, m.Wq * 1.02, m.Wq], "L": [m.L, m.L * 1.01, m.L * 0.99]})
    assert [x.metric for x in v] == ["Wq", "L"] and all(x.agrees for x in v)
    with pytest.raises(ValueError, match="no closed form for"):
        check.compare_all(m, {"throughput": [1.0, 1.0]})


def test_compare_all_joint_level_is_bonferroni():
    reps = {"Wq": [1.0, 1.2, 0.9, 1.1], "L": [3.0, 3.3, 2.9, 3.1]}
    joint = check.compare_all({"Wq": 1.0, "L": 3.0}, reps)
    single = check.compare_all({"Wq": 1.0, "L": 3.0}, reps, joint=False)
    assert joint[0].half_width == pytest.approx(check.interval(reps["Wq"], 0.975)[1])
    assert single[0].half_width == pytest.approx(check.interval(reps["Wq"], 0.95)[1])


def test_little():
    assert check.little(4.0, 2.0, 2.0) and not check.little(4.0, 2.0, 2.5)
