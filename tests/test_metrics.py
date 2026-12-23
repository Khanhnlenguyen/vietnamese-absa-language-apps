import numpy as np
import pytest

from absa.metrics import content_weight, evaluate, polarity


def one_hot(y):
    return np.eye(6)[y]


def test_perfect_prediction():
    y = np.array([[1, 0, 2], [3, 4, 0], [5, 5, 5], [2, 1, 3]])
    r = evaluate(y, one_hot(y), interval=True)
    assert r["overall"]["acc5"] == r["overall"]["macro_f1_3"] == 1
    assert r["overall"]["mae"] == 0
    assert r["ci95"]["acc5"] == [1, 1]


def test_each_content_counts_once():
    y = np.array([[5, 0, 0]] * 9 + [[1, 0, 0]])
    p = one_hot(np.array([[5, 0, 0]] * 10))
    assert evaluate(y, p, ["hay"] * 9 + ["dở"])["overall"]["acc5"] == pytest.approx(0.5)
    assert content_weight(["a", "a", "b"]).tolist() == [0.5, 0.5, 1]


def test_polarity_groups():
    assert polarity(np.arange(1, 6)).tolist() == [0, 0, 1, 2, 2]
