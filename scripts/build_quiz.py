"""Chọn bình luận thật cho trò đố vui "bạn và AI đoán số sao".

Mỗi mức sao lấy cùng một số câu, bốc ngẫu nhiên trong dữ liệu đài quan sát, bỏ câu có trong dữ liệu
gán nhãn. Câu tục, câu vô nghĩa và câu mà số sao trái hẳn với nội dung được loại sau khi đọc (SKIP).
AI chỉ thấy nội dung. Ngưỡng đổi điểm mô hình thành số sao được chọn trên những câu khác.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from build_observatory import quotable  # noqa: E402

from absa.config import OBSERVATORY_APPS, RAW_DIR, SEED, WEB_DIR  # noqa: E402
from absa.data import load_labeled  # noqa: E402
from absa.predict import Predictor  # noqa: E402
from absa.text import normalize  # noqa: E402

PER_STAR = 60
SKIP_FILE = Path(__file__).with_name("quiz_skip.txt")


def key(text: str) -> str:
    return hashlib.sha1(text.encode()).hexdigest()[:8]


def points(guess, stars):
    """Đúng được 2 điểm, lệch một sao được 1 điểm."""
    return np.clip(2 - np.abs(guess - stars), 0, 2)


def best_cuts(score, stars):
    """Bốn ngưỡng cho điểm số cao nhất khi năm mức sao có tỷ lệ bằng nhau."""
    grid, cuts = np.arange(1.2, 5, 0.05), [1.8, 2.6, 3.4, 4.2]
    for _ in range(4):
        for i in range(4):
            lo, hi = (cuts[i - 1] if i else 1), (cuts[i + 1] if i < 3 else 5)
            trial = [c for c in grid if lo < c < hi]
            cuts[i] = max(trial, key=lambda c: points(np.digitize(score, sorted(cuts[:i] + [c] + cuts[i + 1:])) + 1, stars).mean())
    return [round(float(c), 2) for c in cuts]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--list", action="store_true", help="In các câu ứng viên để đọc và loại")
    args = p.parse_args()
    d = pd.read_parquet(RAW_DIR / "scored.parquet", columns=["app", "text", "stars", "date"])
    d["text"] = d["text"].astype(str).str.strip()
    d["norm"] = d["text"].map(normalize)
    d = d[~d["norm"].isin(set(load_labeled()["norm"]))].drop_duplicates("norm")
    d = d[d["norm"].str.count(" ").between(5, 27)]
    d = d[[quotable(r, n) and r.isprintable() for r, n in zip(d["text"], d["norm"])]]
    d = d.sample(frac=1, random_state=SEED)
    skip = set(SKIP_FILE.read_text().split()) if SKIP_FILE.exists() else set()
    d["key"] = d["text"].map(key)
    # Mỗi mức sao lấy tối đa một phần ba từ Duolingo, để các app khác cũng có mặt.
    pool = []
    for s, g in d.groupby("stars"):
        duo = g["app"] == "com.duolingo"
        g = pd.concat([g[duo].head(PER_STAR // 3), g[~duo].head(PER_STAR - PER_STAR // 3)])
        pool.append(g)
    pool = pd.concat(pool)
    if args.list:
        for r in pool.itertuples():
            print(r.key, r.stars, r.text)
        return
    pool = pool[~pool["key"].isin(skip)]

    model = Predictor()

    def overall(text):
        q = model.predict_proba(text)
        said = q.argmax(1) > 0
        e = (q[:, 1:] * np.arange(1, 6)).sum(1) / q[:, 1:].sum(1)
        return e[said].mean() if said.any() else e[1]

    rest = d[~d.index.isin(pool.index)].groupby("stars").sample(1500, random_state=SEED)
    score, stars = np.array([overall(t) for t in rest["text"]]), rest["stars"].to_numpy()
    half = np.random.default_rng(SEED).random(len(rest)) < 0.5
    cuts = best_cuts(score[half], stars[half])
    fair = points(np.digitize(score[~half], cuts) + 1, stars[~half]).mean()
    mine = points(np.digitize([overall(t) for t in pool["text"]], cuts) + 1, pool["stars"].to_numpy()).mean()
    print(f"{len(pool)} câu, ngưỡng {cuts}, AI được {fair * 10:.1f}/20 trên câu ngoài bộ đố, {mine * 10:.1f}/20 trên bộ đố")
    out = {"cuts": cuts, "aiMean": round(float(mine) * 10, 1), "apps": {k: v[0] for k, v in OBSERVATORY_APPS.items()},
           "items": [[r.text, int(r.stars), r.app, str(r.date)[:7]] for r in pool.sample(frac=1, random_state=1).itertuples()]}
    (WEB_DIR / "quiz.js").write_text(
        "globalThis.QUIZ=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    main()
