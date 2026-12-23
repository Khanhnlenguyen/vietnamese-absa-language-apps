"""Chưng cất ViSoBERT sang mô hình nhỏ chạy trong trình duyệt.

Dữ liệu học gồm hai phần:
  1. bình luận có nhãn đã gán trong tập train;
  2. bình luận của đài quan sát, dùng xác suất của ViSoBERT làm nhãn mềm.
Mọi nội dung thuộc tập validation và test bị loại khỏi phần 2.

Cấu hình cuối học thêm bản bỏ dấu của từng câu, vì nhiều người gõ không dấu trên điện thoại.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import scipy.sparse as sp  # noqa: E402
import torch  # noqa: E402

from absa.config import ASPECTS, N_CLASSES, RAW_DIR, REPORT_DIR  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import evaluate  # noqa: E402
from absa.student import fit_student, student_proba, vectorizer  # noqa: E402
from absa.text import normalize, strip_accents  # noqa: E402

MAX_FEATURES = 20000
COLS = [f"{a}_{k}" for a in ASPECTS for k in range(N_CLASSES)]


def load_pseudo(exclude):
    d = pd.read_parquet(RAW_DIR / "scored.parquet", columns=["text", *COLS]).drop_duplicates("text")
    d["norm"] = d["text"].map(normalize)
    d = d[(d["norm"] != "") & ~d["norm"].isin(exclude)].drop_duplicates("norm")
    return d["text"].tolist(), d[COLS].to_numpy(np.float32).reshape(-1, len(ASPECTS), N_CLASSES)


def main():
    train, val, test = split_by_text(load_labeled())
    texts, soft = load_pseudo(set(val["norm"]) | set(test["norm"]))
    y = np.eye(N_CLASSES, dtype=np.float32)[train[ASPECTS].to_numpy()]
    human = train.groupby("norm")["norm"].transform("size").to_numpy() ** -0.5
    labeled = train["X_tho"].tolist()
    print(f"{len(labeled):,} câu có nhãn, {len(texts):,} câu nhãn mềm", flush=True)

    # Mỗi nguồn gồm: câu, nhãn, trọng số. Bản bỏ dấu giữ nguyên nhãn của câu gốc.
    def source(parts):
        boost = 3.0 if "soft" in parts else 1.0
        out = [(labeled, y, human * boost)]
        if "soft" in parts:
            out.append((texts, soft, np.ones(len(texts))))
        if "plain" in parts:
            out += [([strip_accents(t) for t in s], label, 0.5 * w) for s, label, w in list(out)]
        return out

    yv, yt = val[ASPECTS].to_numpy(), test[ASPECTS].to_numpy()
    plain_v, plain_t = val["X_tho"].map(strip_accents), test["X_tho"].map(strip_accents)
    configs = {
        "chỉ nhãn đã gán, tuyến tính": dict(parts=(), hidden=0, lr=0.1),
        "chưng cất, tuyến tính": dict(parts=("soft",), hidden=0, lr=0.05),
        "chưng cất, lớp ẩn 24": dict(parts=("soft",), hidden=24, lr=0.01),
        "chưng cất, lớp ẩn 24, thêm câu bỏ dấu": dict(parts=("soft", "plain"), hidden=24, lr=0.01),
    }
    log, best = {}, None
    for name, c in configs.items():
        t = time.time()
        data = source(c["parts"])
        vec = vectorizer(MAX_FEATURES).fit([s for part in data for s in part[0]])
        X = sp.vstack([vec.transform(s) for s, _, _ in data]).tocsr()
        T, w = np.concatenate([d[1] for d in data]), np.concatenate([d[2] for d in data])
        # Chọn theo validation gồm cả câu gốc lẫn bản bỏ dấu của nó.
        Xv = sp.vstack([vec.transform(val["X_tho"]), vec.transform(plain_v)]).tocsr()
        model, score = fit_student(X, T, w, Xv, np.concatenate([yv, yv]), np.concatenate([val["norm"], "#" + val["norm"]]),
                                   hidden=c["hidden"], lr=c["lr"], epochs=10, log=lambda s: print(s, flush=True))
        proba = student_proba(model, vec.transform(test["X_tho"]))
        r = evaluate(yt, proba, test["norm"], interval=True)
        plain = evaluate(yt, student_proba(model, vec.transform(plain_t)), test["norm"], interval=True)
        log[name] = {"val": score, "test": r, "test_no_accents": plain, "seconds": time.time() - t}
        o, q = r["overall"], plain["overall"]
        print(f"{name}: val {score:.4f} | test F1-3 {o['macro_f1_3']:.4f} acc5 {o['acc5']:.4f}"
              f" | bỏ dấu F1-3 {q['macro_f1_3']:.4f} acc5 {q['acc5']:.4f}", flush=True)
        if best is None or score > best[1]:
            best = (name, score, model, vec, proba)

    name, _, model, vec, proba = best
    print("chọn theo validation:", name)
    runs = REPORT_DIR / "runs"
    np.save(runs / "Student.npy", proba.astype(np.float16))
    out = {"name": "Student", "config": name, "seconds": log[name]["seconds"], "soft_texts": len(texts),
           "params": sum(p.numel() for p in model.parameters()), "test": log[name]["test"]}
    (runs / "Student.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    (REPORT_DIR / "distill.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    state = {k: v.numpy() for k, v in model.state_dict().items()}
    np.savez_compressed(RAW_DIR / "student.npz", vocab=vec.get_feature_names_out().astype(str), idf=vec.idf_, **state)


if __name__ == "__main__":
    torch.set_num_threads(2)
    main()
