"""Mô hình học sâu đa nhiệm: một encoder chung, ba đầu ra cho ba khía cạnh."""

from __future__ import annotations

import copy
import gc
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from torch import nn

from .config import ASPECTS, N_CLASSES, SEED
from .metrics import evaluate
from .text import tokenize

PAD, UNK = 0, 1


class Heads(nn.Module):
    def __init__(self, dim, p):
        super().__init__()
        self.drop = nn.Dropout(p)
        self.out = nn.Linear(dim, len(ASPECTS) * N_CLASSES)

    def forward(self, h):
        return self.out(self.drop(h)).view(-1, len(ASPECTS), N_CLASSES)


class RNNClassifier(nn.Module):
    """Bi-LSTM hoặc Bi-GRU, gộp bằng max và mean pooling."""

    def __init__(self, vocab, kind="lstm", emb=128, hidden=128, p=0.4):
        super().__init__()
        self.emb = nn.Embedding(vocab, emb, padding_idx=PAD)
        rnn = nn.LSTM if kind == "lstm" else nn.GRU
        self.rnn = rnn(emb, hidden, batch_first=True, bidirectional=True)
        self.drop = nn.Dropout(p)
        self.heads = Heads(hidden * 4, p)

    def forward(self, x, mask):
        h, _ = self.rnn(self.drop(self.emb(x)))
        m = mask.unsqueeze(-1).float()
        mean = (h * m).sum(1) / m.sum(1).clamp(min=1)
        return self.heads(torch.cat([h.masked_fill(m == 0, -1e4).amax(1), mean], -1))


class TextCNN(nn.Module):
    def __init__(self, vocab, emb=128, channels=128, p=0.4):
        super().__init__()
        self.emb = nn.Embedding(vocab, emb, padding_idx=PAD)
        self.convs = nn.ModuleList(nn.Conv1d(emb, channels, k, padding=k - 1) for k in (1, 2, 3, 4))
        self.drop = nn.Dropout(p)
        self.heads = Heads(channels * 4, p)

    def forward(self, x, mask):
        h = self.drop(self.emb(x)).transpose(1, 2)
        return self.heads(torch.cat([torch.relu(c(h)).amax(-1) for c in self.convs], -1))


class TransformerClassifier(nn.Module):
    def __init__(self, name, p=0.1):
        super().__init__()
        from transformers import AutoModel

        self.enc = AutoModel.from_pretrained(name)
        self.heads = Heads(self.enc.config.hidden_size, p)

    def forward(self, x, mask):
        h = self.enc(input_ids=x, attention_mask=mask).last_hidden_state
        m = mask.unsqueeze(-1).float()
        return self.heads((h * m).sum(1) / m.sum(1).clamp(min=1))


def build_vocab(texts, min_freq=2):
    count = Counter(t for s in texts for t in tokenize(s))
    return {w: i + 2 for i, (w, c) in enumerate(count.most_common()) if c >= min_freq}


def encode(texts, vocab, max_len=80):
    return [[vocab.get(t, UNK) for t in tokenize(s)][:max_len] or [UNK] for s in texts]


def batches(ids, size, pad, shuffle, rng=None, multiple=1):
    """Gom câu có độ dài gần nhau vào cùng batch để giảm phần đệm."""
    n = len(ids)
    order = np.arange(n)
    if shuffle:
        noise = rng.random(n) * 3
        order = np.argsort([len(s) + e for s, e in zip(ids, noise)], kind="stable")
    else:
        order = np.argsort([len(s) for s in ids], kind="stable")
    chunks = [order[i : i + size] for i in range(0, n, size)]
    if shuffle:
        rng.shuffle(chunks)
    for idx in chunks:
        width = max(len(ids[i]) for i in idx)
        width = -(-width // multiple) * multiple
        x = np.full((len(idx), width), pad)
        for r, i in enumerate(idx):
            x[r, : len(ids[i])] = ids[i]
        x = torch.from_numpy(x)
        yield idx, x, (x != pad).long()


@torch.inference_mode()
def predict(model, ids, pad=PAD, size=64, amp=False):
    model.eval()
    out = np.zeros((len(ids), len(ASPECTS), N_CLASSES), dtype=np.float32)
    for idx, x, m in batches(ids, size, pad, False, multiple=8 if amp else 1):
        with torch.autocast("cpu", torch.bfloat16, enabled=amp):
            logits = model(x, m)
        out[idx] = logits.float().softmax(-1).numpy()
    return out


def class_weights(y, power=0.5):
    w = np.ones((len(ASPECTS), N_CLASSES), dtype=np.float32)
    for a in range(len(ASPECTS)):
        n = np.bincount(y[:, a], minlength=N_CLASSES)
        w[a] = (len(y) / (N_CLASSES * np.maximum(n, 1))) ** power
    return torch.from_numpy(w)


def fit(model, ids, y, val_ids, val_y, val_keys, *, epochs, lr, size=64, pad=PAD, patience=2,
        weight_decay=0.01, warmup=0.0, amp=False, checkpoint=None, log=print):
    """Huấn luyện, giữ lại trọng số tốt nhất theo macro F1 trên tập validation.

    ``checkpoint`` là đường dẫn .pt: trạng thái được ghi ra đĩa sau mỗi epoch thay vì giữ trong
    RAM, và lần chạy sau sẽ tiếp tục từ epoch đang dở.
    """
    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    weight, target = class_weights(y), torch.from_numpy(y)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    total = epochs * (len(ids) // size + 1)
    warm = max(1, int(total * warmup))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min((s + 1) / warm, max(0.0, (total - s) / max(1, total - warm)))
    )
    best, state, bad, history, start, first = -1.0, None, 0, [], time.time(), 1
    best_file = f"{checkpoint}.best" if checkpoint else None
    if checkpoint and Path(checkpoint).exists():
        ck = torch.load(checkpoint, weights_only=False, mmap=True)
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        sched.load_state_dict(ck["sched"])
        rng.bit_generator.state = ck["rng"]
        best, bad, history, first = ck["best"], ck["bad"], ck["history"], len(ck["history"]) + 1
        start -= history[-1]["seconds"]
        del ck
        gc.collect()
        log(f"tiếp tục từ epoch {first}")
    for ep in range(first, epochs + 1):
        model.train()
        loss_sum = 0.0
        for step, (idx, x, m) in enumerate(batches(ids, size, pad, True, rng, 8 if amp else 1), 1):
            with torch.autocast("cpu", torch.bfloat16, enabled=amp):
                logits = model(x, m)
            logits, t = logits.float(), target[idx]
            loss = sum(
                nn.functional.cross_entropy(logits[:, a], t[:, a], weight=weight[a])
                for a in range(len(ASPECTS))
            ) / len(ASPECTS)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            loss_sum += loss.item()
            if step % 100 == 0:
                log(f"  epoch {ep} step {step} loss {loss_sum / step:.4f} {time.time() - start:.0f}s")
        ov = evaluate(val_y, predict(model, val_ids, pad, amp=amp), val_keys)["overall"]
        history.append({"epoch": ep, "loss": loss_sum / step, "seconds": time.time() - start, **ov})
        log(f"epoch {ep} loss {loss_sum / step:.4f} val acc5 {ov['acc5']:.4f} "
            f"F1-5 {ov['macro_f1_5']:.4f} F1-3 {ov['macro_f1_3']:.4f} {time.time() - start:.0f}s")
        improved = ov["macro_f1_5"] > best
        bad = 0 if improved else bad + 1
        if improved:
            best = ov["macro_f1_5"]
            if best_file:
                torch.save(model.state_dict(), best_file)
            else:
                state = copy.deepcopy(model.state_dict())
        if checkpoint:
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                        "rng": rng.bit_generator.state, "best": best, "bad": bad, "history": history}, checkpoint)
        if bad >= patience:
            break
    model.load_state_dict(torch.load(best_file, mmap=True) if best_file else state)
    return history, time.time() - start
