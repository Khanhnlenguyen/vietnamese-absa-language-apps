"""Đọc dữ liệu và chia tập theo nhóm nội dung."""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

from .config import ASPECTS, LABELED_CSV, SEED
from .text import normalize


def load_labeled(path=LABELED_CSV) -> pd.DataFrame:
    """Trả về một dòng cho mỗi bình luận; nhãn 0 là không đề cập, 1..5 là điểm."""
    df = pd.read_csv(path).dropna(subset=["X_tho", *ASPECTS]).copy()
    for a in ASPECTS:
        df[a] = df[a].astype(int).replace(-1, 0)
    df["norm"] = df["X_tho"].map(normalize)
    return df[df["norm"] != ""].reset_index(drop=True)


def split_by_text(df: pd.DataFrame, test_size=0.2, val_size=0.1, seed=SEED):
    """Chia train/val/test sao cho một nội dung chỉ nằm ở đúng một tập."""
    outer = GroupShuffleSplit(1, test_size=test_size, random_state=seed)
    rest, test = next(outer.split(df, groups=df["norm"]))
    inner = GroupShuffleSplit(1, test_size=val_size / (1 - test_size), random_state=seed)
    sub = df.iloc[rest]
    train, val = next(inner.split(sub, groups=sub["norm"]))
    parts = [sub.iloc[train], sub.iloc[val], df.iloc[test]]
    return tuple(p.reset_index(drop=True) for p in parts)
