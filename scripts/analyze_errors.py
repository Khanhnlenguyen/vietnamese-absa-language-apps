"""Mô hình trên web sai ở đâu, và mức chắc chắn của nó có đáng tin không.

Đọc docs/weights.js và reports/runs/ViSoBERT.npy, ghi reports/errors.json. Mỗi nội dung tính một lần.
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import ASPECTS, REPORT_DIR, SEED  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import _macro_f1, content_weight, evaluate, polarity  # noqa: E402
from absa.predict import Predictor  # noqa: E402
from absa.text import strip_accents  # noqa: E402


def calibration(y, proba, w, bins=10):
    """Gom dự đoán theo mức chắc chắn rồi so với tỷ lệ đúng thật (ECE là độ lệch trung bình)."""
    sure, right = proba.max(-1).ravel(), (proba.argmax(-1) == y).ravel()
    ww = np.repeat(w[:, None], len(ASPECTS), 1).ravel()
    which = np.minimum((sure * bins).astype(int), bins - 1)
    rows = []
    for b in range(bins):
        m = which == b
        if ww[m].sum() >= 30:
            rows.append([np.average(sure[m], weights=ww[m]), np.average(right[m], weights=ww[m]), ww[m].sum() / ww.sum()])
    rows = np.array(rows)
    return {"ece": float((np.abs(rows[:, 0] - rows[:, 1]) * rows[:, 2]).sum()), "bins": rows.round(4).tolist()}


def paired(y, a, b, keys, rounds=2000):
    """Chênh lệch F1 theo 3 mức giữa hai mô hình trên cùng các lần bốc mẫu lại."""
    said = y > 0
    w = np.repeat(content_weight(keys)[:, None], len(ASPECTS), 1)[said]
    _, g = np.unique(np.repeat(np.asarray(keys)[:, None], len(ASPECTS), 1)[said], return_inverse=True)
    t, n = polarity(y[said]), g.max() + 1
    cells = []
    for p in (a, b):
        c = np.zeros((n, 9))
        np.add.at(c, (g, t * 3 + polarity(p[..., 1:].argmax(-1)[said] + 1)), w)
        cells.append(c)
    counts = np.random.default_rng(SEED).multinomial(n, np.full(n, 1 / n), size=rounds)
    diff = _macro_f1((counts @ cells[0]).reshape(-1, 3, 3)) - _macro_f1((counts @ cells[1]).reshape(-1, 3, 3))
    return {"diff": float(diff.mean()), "ci95": np.percentile(diff, [2.5, 97.5]).tolist()}


def main():
    _, _, test = split_by_text(load_labeled())
    y, keys, model = test[ASPECTS].to_numpy(), test["norm"].to_numpy(), Predictor()
    w = content_weight(keys)
    proba = np.stack([model.predict_proba(t) for t in test["X_tho"]])
    big = np.load(REPORT_DIR / "runs" / "ViSoBERT.npy").astype(float)

    plain = test["X_tho"].map(strip_accents)
    typed_plain = np.stack([model.predict_proba(t) for t in plain])
    accented = (plain != test["X_tho"]).to_numpy()
    words = test["norm"].str.count(" ").to_numpy() + 1
    mixed = test["norm"].str.contains(r"(?<!\S)(?:nhưng|tuy|mỗi tội)(?!\S)").to_numpy()
    groups = {
        "Câu có dấu": (proba, accented), "Cùng các câu đó, bỏ hết dấu": (typed_plain, accented),
        "1–3 từ": (proba, words <= 3), "4–10 từ": (proba, (words > 3) & (words <= 10)),
        "11–25 từ": (proba, (words > 10) & (words <= 25)), "Trên 25 từ": (proba, words > 25),
        "Có “nhưng”, “tuy”": (proba, mixed), "Không có “nhưng”, “tuy”": (proba, ~mixed),
    }
    slices = {}
    for name, (p, m) in groups.items():
        r = evaluate(y[m], p[m], keys[m], interval=True)
        slices[name] = {"texts": len(np.unique(keys[m])), "acc3": r["overall"]["acc3"], "acc5": r["overall"]["acc5"],
                        "macro_f1_3": r["overall"]["macro_f1_3"], "ci95": r["ci95"]["acc3"]}

    said = y > 0
    s = np.repeat(w[:, None], len(ASPECTS), 1)[said]
    t, f = y[said], proba[..., 1:].argmax(-1)[said] + 1
    wrong = t != f
    out = {
        "calibration": {"Student": calibration(y, proba, w), "ViSoBERT": calibration(y, big, w)},
        "slices": slices,
        "student_vs_visobert": paired(y, proba, big, keys),
        "wrong": {
            "share": float(np.average(wrong, weights=s)),
            "off_by_one": float(np.average(np.abs(t - f)[wrong] == 1, weights=s[wrong])),
            "four_five": float(np.average((np.minimum(t, f)[wrong] == 4), weights=s[wrong])),
            "flipped": float(np.average(np.abs(polarity(t) - polarity(f)) == 2, weights=s)),
        },
    }
    (REPORT_DIR / "errors.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
