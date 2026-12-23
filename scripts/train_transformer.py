"""Fine-tune một mô hình transformer đa nhiệm (mặc định: ViSoBERT).

python scripts/train_transformer.py --model uitnlp/visobert --epochs 3
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch  # noqa: E402

from absa.config import ASPECTS, REPORT_DIR, SEED  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import evaluate  # noqa: E402
from absa.neural import TransformerClassifier, fit, predict  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--model", default="uitnlp/visobert")
p.add_argument("--name", default="ViSoBERT")
p.add_argument("--epochs", type=int, default=3)
p.add_argument("--lr", type=float, default=3e-5)
p.add_argument("--batch", type=int, default=32)
p.add_argument("--max-len", type=int, default=96)
p.add_argument("--checkpoint", help="Tệp .pt để lưu và tiếp tục huấn luyện (tùy chọn)")
args = p.parse_args()

from transformers import AutoTokenizer  # noqa: E402

torch.manual_seed(SEED)
tok = AutoTokenizer.from_pretrained(args.model)
train, val, test = split_by_text(load_labeled())


def enc(d):
    return tok(d["X_tho"].astype(str).tolist(), truncation=True, max_length=args.max_len)["input_ids"]


model = TransformerClassifier(args.model)
history, seconds = fit(
    model, enc(train), train[ASPECTS].values, enc(val), val[ASPECTS].values, val["norm"],
    epochs=args.epochs, lr=args.lr, size=args.batch, pad=tok.pad_token_id, warmup=0.1, amp=True, checkpoint=args.checkpoint,
    log=lambda s: print(s, flush=True),
)
proba = predict(model, enc(test), tok.pad_token_id, amp=True)
out = REPORT_DIR / "runs"
out.mkdir(parents=True, exist_ok=True)
np.save(out / f"{args.name}.npy", proba.astype(np.float16))
result = {
    "name": args.name, "seconds": seconds, "history": history,
    "params": sum(q.numel() for q in model.parameters()),
    "test": evaluate(test[ASPECTS].values, proba, test["norm"], interval=True),
}
(out / f"{args.name}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
print(json.dumps(result["test"]["overall"], indent=1))
