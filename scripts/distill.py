"""Chưng cất ViSoBERT sang mô hình nhỏ chạy trong trình duyệt.

Dữ liệu học gồm hai phần:
  1. bình luận có nhãn đã gán trong tập train;
  2. bình luận của đài quan sát, dùng xác suất của mô hình thầy làm nhãn mềm.
Mọi nội dung thuộc tập validation và test bị loại khỏi phần 2.

Mỗi câu có thêm một bản bỏ dấu, vì nhiều người gõ không dấu trên điện thoại.

Hai cấu hình cuối là thử nghiệm mạng lớn hơn. Cấu hình "hai thầy" có thêm một mạng n-gram lớn học chéo hai nửa
dữ liệu, nhãn mềm là trung bình của mạng đó và ViSoBERT. Điểm validation nhỉnh hơn 0,7 điểm, nhưng tệp nặng gần
gấp đôi và kiểm chứng bằng số sao thật không tốt hơn, nên trang web vẫn dùng cấu hình DEPLOY.

Cấu hình đã có trong reports/distill.json thì không chạy lại. Thêm --fresh để chạy lại từ đầu.
"""

import json
import sys
import time
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import scipy.sparse as sp  # noqa: E402
import torch  # noqa: E402

from absa.config import ASPECTS, N_CLASSES, RAW_DIR, REPORT_DIR, SEED  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import evaluate  # noqa: E402
from absa.student import fit_student, student_proba, vectorizer  # noqa: E402
from absa.text import normalize, strip_accents  # noqa: E402

COLS = [f"{a}_{k}" for a in ASPECTS for k in range(N_CLASSES)]


def load_pseudo(exclude):
    d = pd.read_parquet(RAW_DIR / "scored.parquet", columns=["text", *COLS]).drop_duplicates("text")
    d["norm"] = d["text"].map(normalize)
    d = d[(d["norm"] != "") & ~d["norm"].isin(exclude)].drop_duplicates("norm")
    return d["text"].tolist(), d[COLS].to_numpy(np.float32).reshape(-1, len(ASPECTS), N_CLASSES)


DEPLOY = "chưng cất, lớp ẩn 24, thêm câu bỏ dấu"


def build(data, features):
    """Mỗi nguồn trong ``data`` gồm câu, nhãn và trọng số."""
    vec = vectorizer(features).fit([s for part in data for s in part[0]])
    X = sp.vstack([vec.transform(s) for s, _, _ in data]).tocsr()
    return vec, X, np.concatenate([d[1] for d in data]), np.concatenate([d[2] for d in data])


def with_plain(data):
    """Thêm bản bỏ dấu, giữ nguyên nhãn của câu gốc, trọng số một nửa."""
    return data + [([strip_accents(t) for t in s], label, 0.5 * w) for s, label, w in data]


class Validation:
    """Validation gồm cả câu gốc lẫn bản bỏ dấu của nó."""

    def __init__(self, val):
        self.texts = val["X_tho"].tolist() + val["X_tho"].map(strip_accents).tolist()
        self.y = np.concatenate([val[ASPECTS].to_numpy()] * 2)
        self.keys = np.concatenate([val["norm"], "#" + val["norm"]])

    def fit(self, data, features, hidden, lr, seed=SEED):
        vec, X, target, weight = build(data, features)
        model, score = fit_student(X, target, weight, vec.transform(self.texts), self.y, self.keys, hidden=hidden, lr=lr,
                                   epochs=10, seed=seed, log=lambda s: print(s, flush=True))
        return model, vec, score


def second_teacher(labeled, texts, soft, check):
    """Mạng 64 nút, 60.000 đặc trưng. Mỗi nửa dữ liệu được chấm bởi mô hình học từ nửa kia."""
    texts, out = np.array(texts, dtype=object), np.zeros_like(soft)
    fold = np.random.default_rng(3).permutation(len(texts)) % 2
    for k in (0, 1):
        print(f"thầy thứ hai, nửa {k + 1}", flush=True)
        rest = fold != k
        model, vec, _ = check.fit(with_plain([labeled, (texts[rest].tolist(), soft[rest], np.ones(rest.sum()))]), 60000, 64, 0.01, seed=10 + k)
        out[~rest] = student_proba(model, vec.transform(texts[~rest]))
    return out


def main():
    train, val, test = split_by_text(load_labeled())
    texts, soft = load_pseudo(set(val["norm"]) | set(test["norm"]))
    y = np.eye(N_CLASSES, dtype=np.float32)[train[ASPECTS].to_numpy()]
    human = train.groupby("norm")["norm"].transform("size").to_numpy() ** -0.5
    sentences, check = train["X_tho"].tolist(), Validation(val)
    print(f"{len(sentences):,} câu có nhãn, {len(texts):,} câu nhãn mềm", flush=True)
    labeled = (sentences, y, human * 3.0)  # nhãn đã gán nặng gấp ba nhãn mềm

    @cache
    def both():
        file = RAW_DIR / "teacher2.npy"
        if not file.exists() or "--fresh" in sys.argv:
            np.save(file, second_teacher(labeled, texts, soft, check))
        return (soft + np.load(file)) / 2

    def pseudo(target):
        return (texts, target, np.ones(len(texts)))

    configs = {
        "chỉ nhãn đã gán, tuyến tính": (lambda: [(sentences, y, human)], dict(features=20000, hidden=0, lr=0.1)),
        "chưng cất, tuyến tính": (lambda: [labeled, pseudo(soft)], dict(features=20000, hidden=0, lr=0.05)),
        "chưng cất, lớp ẩn 24": (lambda: [labeled, pseudo(soft)], dict(features=20000, hidden=24, lr=0.01)),
        "chưng cất, lớp ẩn 24, thêm câu bỏ dấu": (lambda: with_plain([labeled, pseudo(soft)]), dict(features=20000, hidden=24, lr=0.01)),
        "32 nút, 30.000 đặc trưng": (lambda: with_plain([labeled, pseudo(soft)]), dict(features=30000, hidden=32, lr=0.01)),
        "32 nút, 30.000 đặc trưng, hai thầy": (lambda: with_plain([labeled, pseudo(both())]), dict(features=30000, hidden=32, lr=0.01)),
    }
    file = REPORT_DIR / "distill.json"
    log = json.loads(file.read_text(encoding="utf-8")) if file.exists() and "--fresh" not in sys.argv else {}
    yt, plain_t = test[ASPECTS].to_numpy(), test["X_tho"].map(strip_accents)
    for name, (data, options) in configs.items():
        if name in log:
            continue
        t = time.time()
        model, vec, score = check.fit(data(), **options)
        proba = student_proba(model, vec.transform(test["X_tho"]))
        plain = student_proba(model, vec.transform(plain_t))
        log[name] = {"val": score, "test": evaluate(yt, proba, test["norm"], interval=True),
                     "test_no_accents": evaluate(yt, plain, test["norm"], interval=True), "seconds": time.time() - t}
        file.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
        o, q = log[name]["test"]["overall"], log[name]["test_no_accents"]["overall"]
        print(f"{name}: val {score:.4f} | test F1-3 {o['macro_f1_3']:.4f} acc5 {o['acc5']:.4f}"
              f" | bỏ dấu F1-3 {q['macro_f1_3']:.4f} acc5 {q['acc5']:.4f}", flush=True)
        if name == DEPLOY:
            runs = REPORT_DIR / "runs"
            np.save(runs / "Student.npy", proba.astype(np.float16))
            out = {"name": "Student", "config": name, "seconds": log[name]["seconds"], "soft_texts": len(texts),
                   "params": sum(p.numel() for p in model.parameters()), "test": log[name]["test"]}
            (runs / "Student.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
            state = {k: v.numpy() for k, v in model.state_dict().items()}
            np.savez_compressed(RAW_DIR / "student.npz", vocab=vec.get_feature_names_out().astype(str), idf=vec.idf_, **state)


if __name__ == "__main__":
    torch.set_num_threads(2)
    main()
