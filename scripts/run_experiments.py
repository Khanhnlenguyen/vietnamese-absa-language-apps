"""Chạy lại toàn bộ thí nghiệm trên CPU và ghi kết quả vào reports/.

python scripts/run_experiments.py            # tất cả
python scripts/run_experiments.py audit      # chỉ kiểm toán rò rỉ dữ liệu
python scripts/run_experiments.py linear deep
"""

import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.metrics import accuracy_score, f1_score  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.svm import LinearSVC  # noqa: E402

from absa.config import (  # noqa: E402
    ASPECTS,
    AUGMENTED_CSV,
    CLEANED_CSV,
    N_CLASSES,
    REPORT_DIR,
    SEED,
)
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import evaluate  # noqa: E402

RUNS = REPORT_DIR / "runs"
RUNS.mkdir(parents=True, exist_ok=True)


def save(name, proba, test, **extra):
    np.save(RUNS / f"{name}.npy", proba.astype(np.float16))
    res = {"name": name, **extra, "test": evaluate(test[ASPECTS].values, proba, test["norm"], interval=True)}
    (RUNS / f"{name}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    o = res["test"]["overall"]
    print(f"{name:24s} acc5 {o['acc5']:.4f}  acc3 {o['acc3']:.4f}  F1-3 {o['macro_f1_3']:.4f}  F1-5 {o['macro_f1_5']:.4f}", flush=True)


# ---------------------------------------------------------------- kiểm toán
def svm_score(tr_x, tr_y, te_x, te_y):
    vec = TfidfVectorizer(max_features=20000, ngram_range=(1, 2))
    clf = LinearSVC(class_weight="balanced").fit(vec.fit_transform(tr_x), tr_y)
    p = clf.predict(vec.transform(te_x))
    return {"acc": accuracy_score(te_y, p), "macro_f1": f1_score(te_y, p, average="macro")}


def augment(df, rng):
    """Tăng cường giống bản gốc, nhưng chỉ áp dụng lên tập train được truyền vào."""
    syn = {
        "tệ": ["dở", "kém", "chán", "thất_vọng"], "tốt": ["ổn", "hay", "ok", "tuyệt_vời"],
        "lỗi": ["bug", "hỏng", "trục_trặc"], "lag": ["giật", "chậm", "đơ"],
        "đắt": ["mắc", "giá_cao", "tốn_kém"], "chán": ["buồn_tẻ", "nhàm"],
        "không": ["chẳng", "chả"], "nhanh": ["mượt", "trơn", "ổn_định"],
    }
    target, rows = df["Label"].value_counts().max(), []
    for _, part in df.groupby("Label"):
        need = target - len(part)
        if need <= 0:
            continue
        picked = part.sample(min(need, len(part)), replace=True, random_state=SEED)
        for text, label in zip(picked["X_clean"], picked["Label"]):
            w = text.split()
            kind = rng.choice(["syn", "del", "swap"])
            if kind == "syn":
                cand = [i for i, t in enumerate(w) if t in syn]
                if cand:
                    i = rng.choice(cand)
                    w[i] = rng.choice(syn[w[i]])
            elif kind == "del" and len(w) > 3:
                w = [t for t in w if rng.random() > 0.1] or w
            elif kind == "swap" and len(w) > 1:
                i, j = rng.sample(range(len(w)), 2)
                w[i], w[j] = w[j], w[i]
            rows.append((" ".join(w), label))
    return pd.concat([df[["X_clean", "Label"]], pd.DataFrame(rows, columns=["X_clean", "Label"])])


def audit():
    """Cùng một SVM, thay đổi dần cách chia dữ liệu."""
    out = {}
    aug = pd.read_csv(AUGMENTED_CSV)
    aug["X_clean"] = aug["X_clean"].astype(str)
    tr, te = train_test_split(aug, test_size=0.2, random_state=SEED, stratify=aug["Label"])
    out["original"] = svm_score(tr.X_clean, tr.Label, te.X_clean, te.Label)
    out["original"]["seen_in_train_clean"] = float(te.X_clean.isin(set(tr.X_clean)).mean())
    out["original"]["seen_in_train_raw"] = float(te.X_tho.isin(set(tr.X_tho)).mean())
    out["original"]["n_test"] = len(te)

    # Từ đây trở đi mọi cấu hình dùng chung một tập test gồm toàn câu chưa từng thấy.
    train, _, test = split_by_text(load_labeled())
    long = pd.read_csv(CLEANED_CSV).melt(
        id_vars=["STT", "X_tho", "X_clean"], value_vars=ASPECTS, value_name="Label"
    ).dropna()
    long = long[long["Label"] != -1].astype({"Label": int, "X_clean": str})
    tr, te = long[long.STT.isin(train.STT)], long[long.STT.isin(test.STT)]
    atr = augment(tr, random.Random(SEED))
    out["unseen_aug_train"] = svm_score(atr.X_clean, atr.Label, te.X_clean, te.Label)
    out["unseen_no_aug"] = svm_score(tr.X_clean, tr.Label, te.X_clean, te.Label)

    from absa.linear import LinearABSA

    kept = test[test.STT.isin(te.STT)]
    y = kept[ASPECTS].values
    proba = LinearABSA(C=1.0, balance=0.5).fit(train["X_tho"], train[ASPECTS].values).predict_proba(kept["X_tho"])
    m, forced = y > 0, proba[..., 1:].argmax(-1) + 1
    out["unseen_new_pipeline"] = {
        "acc": accuracy_score(y[m], forced[m]),
        "macro_f1": f1_score(y[m], forced[m], average="macro"),
    }
    for k in ("unseen_aug_train", "unseen_no_aug", "unseen_new_pipeline"):
        out[k]["n_test"] = int(m.sum())
    assert m.sum() == len(te)

    # Mức đồng thuận của chính bộ nhãn trên những câu xuất hiện từ hai lần trở lên.
    df = load_labeled()
    agree = {}
    hit = tot = 0
    for asp in ASPECTS:
        d = df[df[asp] > 0]
        d = d[d.groupby("norm")["norm"].transform("size") > 1]
        top = d.groupby("norm")[asp].agg(lambda s: s.value_counts().iloc[0]).sum()
        agree[asp] = {"rows": len(d), "agreement": top / len(d)}
        hit, tot = hit + top, tot + len(d)
    out["label_agreement"] = {**agree, "overall": {"rows": tot, "agreement": hit / tot}}

    cleaned = pd.read_csv(CLEANED_CSV)
    has_hay = df["norm"].str.split().map(lambda w: "hay" in w)
    out["hay"] = {
        "comments": int(has_hay.sum()),
        "comments_total": len(df),
        "dropped_rows": 30000 - len(cleaned),
    }
    (REPORT_DIR / "audit.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print(json.dumps(out, indent=1, ensure_ascii=False, default=float), flush=True)


# ---------------------------------------------------------------- mô hình tuyến tính
def linear(train, val, test):
    from absa.linear import LinearABSA
    from absa.text import features

    y = train[ASPECTS].values
    prior = np.stack([np.bincount(y[:, i], minlength=N_CLASSES) / len(y) for i in range(3)])
    save("Majority", np.repeat(prior[None], len(test), 0), test, seconds=0, params=0)

    t = time.time()
    m = LinearABSA(C=1.0, balance=0.5).fit(train["X_tho"], y)
    n = sum(c.coef_.size for c in m.models)
    save("LogReg", m.predict_proba(test["X_tho"]), test,
         seconds=time.time() - t, params=n)

    t = time.time()
    vec = TfidfVectorizer(analyzer=features, max_features=20000, min_df=3, sublinear_tf=True)
    X, Xt = vec.fit_transform(train["X_tho"]), vec.transform(test["X_tho"])
    proba = np.full((len(test), 3, N_CLASSES), -50.0)
    for i in range(3):
        clf = LinearSVC(C=0.2, class_weight="balanced").fit(X, y[:, i])
        proba[:, i, clf.classes_] = clf.decision_function(Xt)
    e = np.exp(proba - proba.max(-1, keepdims=True))
    save("LinearSVM", e / e.sum(-1, keepdims=True), test,
         seconds=time.time() - t, params=n)


# ---------------------------------------------------------------- học sâu
def deep(train, val, test):
    import torch

    from absa.neural import RNNClassifier, TextCNN, build_vocab, encode, fit, predict

    vocab = build_vocab(train["X_tho"])
    ids = {k: encode(d["X_tho"], vocab) for k, d in (("tr", train), ("va", val), ("te", test))}
    size = len(vocab) + 2
    for name, make in {
        "TextCNN": lambda: TextCNN(size),
        "Bi-GRU": lambda: RNNClassifier(size, "gru"),
        "Bi-LSTM": lambda: RNNClassifier(size, "lstm"),
    }.items():
        torch.manual_seed(SEED)
        model = make()
        hist, sec = fit(model, ids["tr"], train[ASPECTS].values, ids["va"], val[ASPECTS].values, val["norm"],
                        epochs=8, lr=1e-3)
        save(name, predict(model, ids["te"]), test, seconds=sec, history=hist,
             params=sum(p.numel() for p in model.parameters()))


if __name__ == "__main__":
    todo = sys.argv[1:] or ["audit", "linear", "deep"]
    if "audit" in todo:
        audit()
    parts = split_by_text(load_labeled())
    if "linear" in todo:
        linear(*parts)
    if "deep" in todo:
        deep(*parts)
