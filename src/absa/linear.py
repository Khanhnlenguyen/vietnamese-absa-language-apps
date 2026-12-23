"""TF-IDF kết hợp Logistic Regression, một bộ phân loại cho mỗi khía cạnh."""

from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from .config import ASPECTS, N_CLASSES
from .text import features


class LinearABSA:
    def __init__(self, C=2.0, max_features=20000, min_df=3, balance=0.5):
        self.C, self.balance = C, balance
        self.vec = TfidfVectorizer(
            analyzer=features, max_features=max_features, min_df=min_df, sublinear_tf=True
        )
        self.models: list[LogisticRegression] = []

    def _weights(self, y):
        """balance=0 giữ nguyên phân bố, balance=1 tương đương class_weight='balanced'."""
        n = np.bincount(y, minlength=N_CLASSES)
        w = {c: (len(y) / (N_CLASSES * n[c])) ** self.balance for c in range(N_CLASSES) if n[c]}
        return w

    def fit(self, texts, y):
        X = self.vec.fit_transform(texts)
        self.models = []
        for i in range(len(ASPECTS)):
            clf = LogisticRegression(C=self.C, max_iter=400, class_weight=self._weights(y[:, i]))
            self.models.append(clf.fit(X, y[:, i]))
        return self

    def predict_proba(self, texts) -> np.ndarray:
        X = self.vec.transform(texts)
        out = np.zeros((X.shape[0], len(ASPECTS), N_CLASSES))
        for i, clf in enumerate(self.models):
            out[:, i, clf.classes_] = clf.predict_proba(X)
        return out
