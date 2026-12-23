"""Bộ chỉ số chung cho mọi mô hình.

``proba`` có dạng (số câu, 3 khía cạnh, 6 lớp); ``y`` có dạng (số câu, 3 khía cạnh).

Trong dữ liệu, vài câu như "rất hay" lặp lại hàng trăm lần. Nếu đếm theo dòng thì điểm số chủ
yếu phụ thuộc vào việc câu nào tình cờ rơi vào tập test. Vì vậy mỗi dòng có trọng số
1 / (số lần nội dung đó xuất hiện), tức là mỗi nội dung chỉ được tính một lần.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, f1_score

from .config import ASPECTS, SEED


def polarity(score: np.ndarray) -> np.ndarray:
    """1-2 là tiêu cực (0), 3 là trung tính (1), 4-5 là tích cực (2)."""
    return np.digitize(score, [2.5, 3.5])


def content_weight(keys) -> np.ndarray:
    _, inv, n = np.unique(np.asarray(keys, dtype=str), return_inverse=True, return_counts=True)
    return 1.0 / n[inv]


def _macro_f1(cm: np.ndarray) -> np.ndarray:
    tp = np.diagonal(cm, axis1=-2, axis2=-1)
    total = cm.sum(-1) + cm.sum(-2)
    return (2 * tp / np.maximum(total, 1e-12)).mean(-1)


def _interval(t, p, k, w, group, rounds=1000):
    """Khoảng tin cậy 95% của accuracy và macro F1, bootstrap theo nội dung bình luận."""
    _, g = np.unique(group, return_inverse=True)
    n = g.max() + 1
    cell = np.zeros((n, k * k))
    np.add.at(cell, (g, t * k + p), w)
    counts = np.random.default_rng(SEED).multinomial(n, np.full(n, 1 / n), size=rounds)
    cms = (counts @ cell).reshape(rounds, k, k)
    acc = np.trace(cms, axis1=1, axis2=2) / cms.sum((1, 2))
    return [np.percentile(v, [2.5, 97.5]).tolist() for v in (acc, _macro_f1(cms))]


def evaluate(y: np.ndarray, proba: np.ndarray, keys=None, interval=False) -> dict:
    n = len(y)
    keys = np.arange(n) if keys is None else np.asarray(keys, dtype=str)
    w = content_weight(keys)
    pred = proba.argmax(-1)
    forced = proba[..., 1:].argmax(-1) + 1  # điểm tốt nhất khi biết khía cạnh có được nhắc

    def acc(a, b, s):
        return float(accuracy_score(a, b, sample_weight=s)) if len(a) else 0.0

    def f1(a, b, s):
        return float(f1_score(a, b, average="macro", sample_weight=s, zero_division=0)) if len(a) else 0.0

    out: dict = {"aspects": {}}
    for i, a in enumerate(ASPECTS):
        m = y[:, i] > 0
        t, f = y[m, i], forced[m, i]
        out["aspects"][a] = {
            "support": int(m.sum()),
            "mention_f1": float(f1_score(m, pred[:, i] > 0, sample_weight=w, zero_division=0)),
            "macro_f1_6": f1(y[:, i], pred[:, i], w),
            "acc5": acc(t, f, w[m]),
            "acc3": acc(polarity(t), polarity(f), w[m]),
            "macro_f1_3": f1(polarity(t), polarity(f), w[m]),
        }
    m = y > 0
    s = np.repeat(w[:, None], len(ASPECTS), 1)[m]
    t, f = y[m], forced[m]
    t3, f3 = polarity(t), polarity(f)
    out["overall"] = {
        "acc5": acc(t, f, s),
        "macro_f1_5": f1(t, f, s),
        "acc3": acc(t3, f3, s),
        "macro_f1_3": f1(t3, f3, s),
        "within_1": float(np.average(np.abs(t - f) <= 1, weights=s)),
        "mae": float(np.average(np.abs(t - f), weights=s)),
        "mean_macro_f1_6": float(np.mean([v["macro_f1_6"] for v in out["aspects"].values()])),
    }
    if interval:
        g = np.repeat(keys[:, None], len(ASPECTS), 1)[m]
        a5, m5 = _interval(t - 1, f - 1, 5, s, g)
        a3, m3 = _interval(t3, f3, 3, s, g)
        out["ci95"] = {"acc5": a5, "macro_f1_5": m5, "acc3": a3, "macro_f1_3": m3}
    return out
