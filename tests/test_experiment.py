import numpy as np

from forget_me.experiment import interval


def test_interval_surrounds_the_rate():
    hits = [[True, False], [True, True], [False, False], [True, False], [True, True]]
    result = interval(hits, np.random.default_rng(0))
    assert result["rate"] == 0.6
    assert 0 <= result["low"] < 0.6 < result["high"] <= 1


def test_interval_collapses_when_everyone_agrees():
    result = interval([[True]] * 5, np.random.default_rng(0))
    assert result == {"rate": 1.0, "low": 1.0, "high": 1.0}
