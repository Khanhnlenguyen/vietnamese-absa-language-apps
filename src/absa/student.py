"""Mô hình học trò: n-gram TF-IDF và một mạng nhỏ, học từ nhãn đã gán và từ xác suất của ViSoBERT."""

from __future__ import annotations

import copy

import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from torch import nn

from .config import ASPECTS, N_CLASSES, SEED
from .metrics import evaluate
from .text import features


class Student(nn.Module):
    """hidden=0 là hồi quy tuyến tính; hidden>0 thêm một lớp ẩn ReLU."""

    def __init__(self, vocab: int, hidden: int = 0, p: float = 0.2):
        super().__init__()
        self.hidden = hidden
        out = len(ASPECTS) * N_CLASSES
        self.emb = nn.Parameter(torch.zeros(vocab, hidden or out))
        self.bias = nn.Parameter(torch.zeros(hidden or out))
        self.drop = nn.Dropout(p)
        if hidden:
            nn.init.normal_(self.emb, std=0.3)
            self.head = nn.Linear(hidden, out)

    def forward(self, x):
        h = torch.sparse.mm(x, self.emb) + self.bias
        if self.hidden:
            h = self.head(self.drop(torch.relu(h)))
        return h.view(-1, len(ASPECTS), N_CLASSES)


def to_torch(X):
    return torch.sparse_csr_tensor(
        torch.from_numpy(X.indptr.astype(np.int64)), torch.from_numpy(X.indices.astype(np.int64)),
        torch.from_numpy(X.data.astype(np.float32)), size=X.shape,
    )


@torch.inference_mode()
def student_proba(model, X, size=8192):
    model.eval()
    out = [model(to_torch(X[i : i + size])).softmax(-1).numpy() for i in range(0, X.shape[0], size)]
    return np.concatenate(out)


def vectorizer(max_features=40000):
    return TfidfVectorizer(analyzer=features, max_features=max_features, min_df=4, sublinear_tf=True, dtype=np.float32)


def fit_student(X, target, weight, Xv, yv, keys, *, hidden=0, lr=0.02, epochs=12, size=1024, wd=0.0, seed=SEED, log=print):
    """Tối thiểu hóa entropy chéo với nhãn mềm ``target`` (n, 3, 6), giữ epoch tốt nhất trên validation."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = Student(X.shape[1], hidden)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
    steps = epochs * (X.shape[0] // size + 1)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps, pct_start=0.15)
    T, w = torch.from_numpy(target.astype(np.float32)), torch.from_numpy(weight.astype(np.float32))
    best, state = -1.0, None
    for ep in range(1, epochs + 1):
        model.train()
        order = rng.permutation(X.shape[0])
        for i in range(0, len(order), size):
            idx = np.sort(order[i : i + size])
            logp = model(to_torch(X[idx])).log_softmax(-1)
            loss = -((T[idx] * logp).sum(-1).mean(-1) * w[idx]).sum() / w[idx].sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        ov = evaluate(yv, student_proba(model, Xv), keys)["overall"]
        score = ov["macro_f1_3"] + ov["macro_f1_5"]
        log(f"  epoch {ep} loss {loss.item():.3f} F1-3 {ov['macro_f1_3']:.4f} F1-5 {ov['macro_f1_5']:.4f} acc5 {ov['acc5']:.4f}")
        if score > best:
            best, state = score, copy.deepcopy(model.state_dict())
    model.load_state_dict(state)
    return model, best / 2
