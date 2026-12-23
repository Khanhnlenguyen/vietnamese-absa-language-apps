"""Dự đoán bằng đúng bộ trọng số mà web sử dụng, chỉ cần NumPy.

python -m absa.predict "Bài học hay nhưng gói pro đắt quá"
"""

from __future__ import annotations

import base64
import json
import math
import sys
from collections import Counter

import numpy as np

from .config import ASPECT_VI, ASPECTS, N_CLASSES, WEB_DIR
from .text import features, tokenize

LEVELS = ["không nhắc tới", "rất tệ", "tệ", "bình thường", "tốt", "rất tốt"]


class Predictor:
    """TF-IDF n-gram, một lớp ẩn ReLU và ba đầu ra softmax. Trọng số đọc từ docs/weights.js."""

    def __init__(self, path=WEB_DIR / "weights.js"):
        raw = json.loads(path.read_text(encoding="utf-8").split("=", 1)[1].rstrip().rstrip(";"))

        def arr(key, dtype):
            return np.frombuffer(base64.b64decode(raw[key]), dtype)

        self.vocab = {v: i for i, v in enumerate(raw["vocab"].split("\n"))}
        self.idf = arr("idf", "<u2") * raw["idfScale"]
        hidden = len(raw["embScale"])
        self.emb = arr("emb", np.int8).reshape(-1, hidden)
        self.emb_scale = np.array(raw["embScale"])
        self.bias = np.array(raw["bias"])
        self.head = arr("head", "<f4").reshape(-1, hidden)
        self.head_bias = np.array(raw["headBias"])

    def predict_proba(self, text: str) -> np.ndarray:
        """Ma trận 3 khía cạnh x 6 lớp (lớp 0 là không nhắc tới)."""
        tf = Counter(self.vocab[f] for f in features(text) if f in self.vocab)
        h = self.bias.copy()
        if tf:
            idx = np.array(list(tf))
            x = np.array([1 + math.log(c) for c in tf.values()]) * self.idf[idx]
            h = h + (x / np.linalg.norm(x)) @ self.emb[idx] * self.emb_scale
        z = (self.head @ np.maximum(h, 0) + self.head_bias).reshape(len(ASPECTS), N_CLASSES)
        e = np.exp(z - z.max(1, keepdims=True))
        return e / e.sum(1, keepdims=True)

    def predict(self, text: str) -> dict[str, int]:
        """Điểm 1-5 cho từng khía cạnh, hoặc -1 nếu không nhắc tới."""
        if not tokenize(text):
            return dict.fromkeys(ASPECTS, -1)
        p = self.predict_proba(text)
        return {a: int(p[i, 1:].argmax()) + 1 if p[i].argmax() else -1 for i, a in enumerate(ASPECTS)}


def main(argv=None):
    texts = argv if argv is not None else sys.argv[1:]
    if not texts:
        sys.exit('Cách dùng: python -m absa.predict "bình luận" ["bình luận khác" ...]')
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    model = Predictor()
    for t in texts:
        print(t)
        for a, s in model.predict(t).items():
            print(f"  {ASPECT_VI[a]:<9} {LEVELS[max(s, 0)]}" + (f" ({s}/5)" if s > 0 else ""))


if __name__ == "__main__":
    main()
