from absa.data import split_by_text
from absa.text import features, normalize, tokenize


def test_keeps_hay_as_sentiment():
    assert tokenize("App rất HAY") == ["app", "rất", "hay"]


def test_teencode_elongation_and_emoticon():
    assert normalize("app ko lag, hayyyy :)))") == "app không lag hay emosmile"
    assert normalize("chán :(") == "chán emosad"


def test_emoji_is_kept_and_punctuation_removed():
    assert tokenize("👍!!! ok...") == ["👍", "ok"]


def test_empty_input():
    assert tokenize("... ???") == []
    assert features("") == []


def test_split_has_no_shared_text():
    import pandas as pd

    df = pd.DataFrame({"norm": [f"câu {i % 40}" for i in range(400)]})
    parts = [set(p["norm"]) for p in split_by_text(df)]
    assert not (parts[0] & parts[1] or parts[0] & parts[2] or parts[1] & parts[2])
    assert sum(map(len, parts)) == 40
