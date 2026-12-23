import json
from pathlib import Path

import numpy as np
import pytest

from absa.predict import Predictor


@pytest.fixture(scope="module")
def model():
    return Predictor()


def test_matches_recorded_probabilities(model):
    cases = json.loads((Path(__file__).parent / "fixtures/parity.json").read_text(encoding="utf-8"))
    for c in cases:
        assert np.abs(model.predict_proba(c["text"]) - np.array(c["proba"])).max() < 1e-3


@pytest.mark.parametrize(
    ("text", "aspect", "low", "high"),
    [
        ("App lag kinh khủng", "App_Performance", 1, 2),
        ("ứng dụng tuyệt vời", "App_Performance", 4, 5),
        ("Bài học hay nhưng giá quá đắt", "Cost", 1, 2),
        ("Bài học hay nhưng giá quá đắt", "Lesson_Quality", 4, 5),
    ],
)
def test_obvious_comments(model, text, aspect, low, high):
    assert low <= model.predict(text)[aspect] <= high


def test_empty_comment_mentions_nothing(model):
    assert set(model.predict("...").values()) == {-1}
