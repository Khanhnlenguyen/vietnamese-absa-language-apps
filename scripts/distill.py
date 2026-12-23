"""Chưng cất ViSoBERT sang mô hình nhỏ chạy trong trình duyệt.

Dữ liệu học gồm hai phần:
  1. bình luận có nhãn đã gán trong tập train;
  2. bình luận của đài quan sát, dùng xác suất của ViSoBERT làm nhãn mềm.
Mọi nội dung thuộc tập validation và test bị loại khỏi phần 2.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch  # noqa: E402

from absa.config import ASPECTS, N_CLASSES, RAW_DIR, REPORT_DIR, ROOT  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import evaluate  # noqa: E402
from absa.student import fit_student, student_proba, vectorizer  # noqa: E402
from absa.text import normalize  # noqa: E402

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
    print(f"{len(train):,} câu có nhãn, {len(texts):,} câu nhãn mềm", flush=True)

    vec = vectorizer(int(sys.argv[1]) if len(sys.argv) > 1 else 20000)
    vec.fit(texts + train["X_tho"].tolist())
    Xh, Xp = vec.transform(train["X_tho"]), vec.transform(texts)
    Xv, Xt = vec.transform(val["X_tho"]), vec.transform(test["X_tho"])
    import scipy.sparse as sp

    configs = {
        "chỉ nhãn đã gán, tuyến tính": dict(pseudo=False, hidden=0, lr=0.1),
        "chưng cất, tuyến tính": dict(pseudo=True, hidden=0, lr=0.05, boost=3.0),
        "chưng cất, lớp ẩn 24": dict(pseudo=True, hidden=24, lr=0.01, boost=3.0),
    }
    log, best = {}, None
    for name, c in configs.items():
        t = time.time()
        if c["pseudo"]:
            X = sp.vstack([Xh, Xp]).tocsr()
            T, w = np.concatenate([y, soft]), np.concatenate([human * c["boost"], np.ones(len(texts))])
        else:
            X, T, w = Xh, y, human
        model, score = fit_student(X, T, w, Xv, val[ASPECTS].to_numpy(), val["norm"], hidden=c["hidden"], lr=c["lr"],
                                   epochs=10, log=lambda s: print(s, flush=True))
        r = evaluate(test[ASPECTS].to_numpy(), student_proba(model, Xt), test["norm"], interval=True)
        log[name] = {"val": score, "test": r, "seconds": time.time() - t}
        o = r["overall"]
        print(f"{name}: val {score:.4f} | test F1-3 {o['macro_f1_3']:.4f} F1-5 {o['macro_f1_5']:.4f} acc5 {o['acc5']:.4f}", flush=True)
        if best is None or score > best[1]:
            best = (name, score, model, c)

    name, _, model, c = best
    print("chọn theo validation:", name)
    proba = student_proba(model, Xt)
    runs = REPORT_DIR / "runs"
    np.save(runs / "Student.npy", proba.astype(np.float16))
    out = {"name": "Student", "config": name, "seconds": log[name]["seconds"],
           "params": sum(p.numel() for p in model.parameters()), "test": log[name]["test"]}
    (runs / "Student.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    (REPORT_DIR / "distill.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    state = {k: v.numpy() for k, v in model.state_dict().items()}
    (ROOT / "models").mkdir(exist_ok=True)
    np.savez_compressed(RAW_DIR / "student.npz", vocab=vec.get_feature_names_out().astype(str), idf=vec.idf_, **state)


if __name__ == "__main__":
    torch.set_num_threads(2)
    main()
