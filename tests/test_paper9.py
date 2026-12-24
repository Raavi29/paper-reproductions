import numpy as np

from paper9_deeplog.deeplog import score, windows, worst_rank
from paper9_deeplog.rules import learn


def test_windows_pad_short_sessions():
    x, y, owner = windows([(5, 6), tuple(range(1, 13))])
    assert x[0].tolist() == [0] * 9 + [5]
    assert y.tolist() == [6, 11, 12]
    assert owner.tolist() == [0, 1, 1]


def test_worst_rank_finds_the_least_expected_key():
    class AlwaysKeyOne:
        """Thinks key 1 is best, then key 2, then key 3, and so on."""
        def predict(self, x, **_):
            return np.tile(-np.arange(30.0), (len(x), 1)) + 1

    sessions = [(1,) * 12, (1,) * 10 + (4, 1), (1,) * 12]
    # key 0 gets the top place in this fake model, so key 1 has rank 1
    assert worst_rank(AlwaysKeyOne(), sessions).tolist() == [1, 4, 1]


def test_score_with_the_counts_from_the_paper():
    assert score(833, 619, 15200)["f1"] == 0.9526


def test_rules_on_small_sessions():
    rules = learn([(1, 2, 3), (1, 2, 2, 3)])
    assert not any(rule((1, 2, 3)) for rule in rules.values())
    assert rules["new key"]((1, 9, 3))
    assert rules["length"]((1, 2))
    assert rules["new pair"]((1, 3, 2))
    assert rules["new counts"]((1, 1, 2, 3))
    assert rules["count range"]((2, 3)) and not rules["count range"]((3, 2, 1))
