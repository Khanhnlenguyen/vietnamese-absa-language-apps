"""Chấm toàn bộ bình luận của đài quan sát bằng transformer đã huấn luyện.

python scripts/score_reviews.py --weights duong/dan/visobert.pt.best

Kết quả là data/raw/scored.parquet với xác suất ba khía cạnh. Câu trùng nhau chỉ chấm một lần.
Có thể dừng và chạy tiếp: mỗi khối chấm xong được lưu riêng.
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch  # noqa: E402

from absa.config import ASPECTS, N_CLASSES, RAW_DIR  # noqa: E402
from absa.neural import TransformerClassifier, predict  # noqa: E402

CHUNK = 12800


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default="uitnlp/visobert")
    p.add_argument("--weights", required=True)
    p.add_argument("--max-len", type=int, default=96)
    args = p.parse_args()
    from transformers import AutoTokenizer

    df = pd.concat([pd.read_csv(f, dtype={"version": str}) for f in sorted(RAW_DIR.glob("*.csv.gz"))])
    df["text"] = df["text"].astype(str)
    codes, uniq = pd.factorize(df["text"])
    order = np.argsort([len(t) for t in uniq], kind="stable")
    print(f"{len(df):,} bình luận, {len(uniq):,} câu khác nhau", flush=True)

    tok = AutoTokenizer.from_pretrained(args.model)
    model = TransformerClassifier(args.model)
    model.load_state_dict(torch.load(args.weights, mmap=True))
    parts = RAW_DIR / "parts"
    parts.mkdir(exist_ok=True)
    start = time.time()
    for n, i in enumerate(range(0, len(uniq), CHUNK)):
        f = parts / f"{n:04d}.npy"
        if f.exists():
            continue
        texts = [uniq[j] for j in order[i : i + CHUNK]]
        ids = tok(texts, truncation=True, max_length=args.max_len)["input_ids"]
        np.save(f, predict(model, ids, tok.pad_token_id, amp=True).astype(np.float16))
        print(f"{min(i + CHUNK, len(uniq)):,}/{len(uniq):,}  {time.time() - start:.0f}s", flush=True)

    proba = np.zeros((len(uniq), len(ASPECTS), N_CLASSES), dtype=np.float16)
    proba[order] = np.concatenate([np.load(f) for f in sorted(parts.glob("*.npy"))])
    flat = proba[codes].reshape(len(df), -1)
    cols = [f"{a}_{k}" for a in ASPECTS for k in range(N_CLASSES)]
    out = pd.concat([df.reset_index(drop=True), pd.DataFrame(flat.astype(np.float32), columns=cols)], axis=1)
    out.to_parquet(RAW_DIR / "scored.parquet", index=False)
    print("xong", out.shape, flush=True)


if __name__ == "__main__":
    main()
