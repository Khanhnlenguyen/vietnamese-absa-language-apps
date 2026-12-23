"""Chấm toàn bộ bình luận của đài quan sát bằng transformer đã huấn luyện.

python scripts/score_reviews.py --weights duong/dan/visobert.pt.best

Kết quả là data/raw/scored.parquet với xác suất ba khía cạnh. Câu trùng nhau chỉ chấm một lần.
Mỗi khối chấm xong được lưu riêng, nên có thể dừng, chạy tiếp, hoặc thu thập thêm rồi chỉ chấm câu mới.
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
COLS = [f"{a}_{k}" for a in ASPECTS for k in range(N_CLASSES)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default="uitnlp/visobert")
    p.add_argument("--weights", required=True)
    p.add_argument("--max-len", type=int, default=96)
    args = p.parse_args()
    from transformers import AutoTokenizer

    df = pd.concat([pd.read_csv(f, dtype={"version": str}) for f in sorted(RAW_DIR.glob("*.csv.gz"))])
    df["text"] = df["text"].astype(str)
    parts = RAW_DIR / "parts"
    parts.mkdir(exist_ok=True)
    done = [pd.read_parquet(f) for f in sorted(parts.glob("*.parquet"))]
    known = set().union(*(d["text"] for d in done))
    new = sorted({t for t in df["text"] if t not in known}, key=len)
    print(f"{len(df):,} bình luận, đã chấm {len(known):,} câu, còn {len(new):,} câu", flush=True)

    if new:
        tok = AutoTokenizer.from_pretrained(args.model)
        model = TransformerClassifier(args.model)
        model.load_state_dict(torch.load(args.weights, mmap=True))
    start = time.time()
    for i in range(0, len(new), CHUNK):
        texts = new[i : i + CHUNK]
        ids = tok(texts, truncation=True, max_length=args.max_len)["input_ids"]
        proba = predict(model, ids, tok.pad_token_id, amp=True).reshape(len(texts), -1)
        d = pd.DataFrame(proba.astype(np.float32), columns=COLS)
        d.insert(0, "text", texts)
        d.to_parquet(parts / f"{len(done):04d}.parquet", index=False)
        done.append(d)
        print(f"{min(i + CHUNK, len(new)):,}/{len(new):,}  {time.time() - start:.0f}s", flush=True)

    out = df.merge(pd.concat(done).drop_duplicates("text"), on="text", how="left")
    assert out[COLS[0]].notna().all()
    out.to_parquet(RAW_DIR / "scored.parquet", index=False)
    print("xong", out.shape, flush=True)


if __name__ == "__main__":
    main()
