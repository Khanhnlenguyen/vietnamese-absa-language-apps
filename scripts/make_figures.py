"""Vẽ toàn bộ biểu đồ trong reports/figures từ dữ liệu và kết quả đã lưu."""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import APP_NAMES, ASPECT_VI, ASPECTS, FIGURE_DIR, REPORT_DIR  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402

INK, SOFT, LINE = "#2c2060", "#625b85", "#d9dcf0"
BAD, BAD2, MID, GOOD2, GOOD = "#c22f45", "#e59aa6", "#c9cad6", "#a897de", "#5b3fb5"
LEVEL = [BAD, BAD2, MID, GOOD2, GOOD]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10.5, "text.color": INK, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": LINE, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlecolor": INK, "figure.dpi": 160, "savefig.bbox": "tight", "savefig.pad_inches": 0.25,
})
NAMES = {"Majority": "Luôn đoán lớp đông nhất", "LogReg": "Logistic Regression", "LinearSVM": "Linear SVM"}


def vn(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def save(fig, name):
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_DIR / f"{name}.png", facecolor="white")
    plt.close(fig)


def label_distribution(df):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.1), sharey=True, layout="constrained")
    for ax, a in zip(axes, ASPECTS):
        n = np.bincount(df[a], minlength=6)
        ax.bar(range(6), n, color=["#eceaf3", *LEVEL], width=0.72)
        for i, v in enumerate(n):
            ax.text(i, v + 350, f"{v:,}".replace(",", "."), ha="center", fontsize=9)
        ax.set(title=ASPECT_VI[a], xticks=range(6), xticklabels=["không\nnhắc", *"12345"], yticks=[])
        ax.spines["left"].set_visible(False)
        ax.tick_params(length=0)
    fig.suptitle("Phần lớn bình luận khen bài học và ứng dụng, rất ít người nói về chi phí",
                 x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "label_distribution")


def app_sentiment(df):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True, layout="constrained")
    apps = sorted(APP_NAMES, key=lambda k: (df[(df.App == k) & (df.App_Performance > 0)].App_Performance >= 4).mean())
    for ax, a in zip(axes, ASPECTS):
        for y, app in enumerate(apps):
            d = df.loc[(df.App == app) & (df[a] > 0), a]
            left = 0
            for part, color, ink in (((d <= 2).mean(), BAD, "white"), ((d == 3).mean(), MID, INK), ((d >= 4).mean(), GOOD, "white")):
                ax.barh(y, part, left=left, color=color, height=0.66, edgecolor="white", linewidth=1.6)
                if part > 0.09:
                    ax.text(left + part / 2, y, f"{part:.0%}", ha="center", va="center", color=ink, fontsize=9)
                left += part
        ax.set(title=ASPECT_VI[a], xlim=(0, 1), xticks=[], yticks=range(len(apps)), yticklabels=[APP_NAMES[k] for k in apps])
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.tick_params(length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BAD, MID, GOOD)]
    fig.legend(handles, ["Tệ (1–2)", "Bình thường (3)", "Tốt (4–5)"], loc="outside lower left", ncols=3, frameon=False)
    fig.suptitle("Chi phí là điểm bị chê nhiều nhất ở mọi ứng dụng", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "app_sentiment")


def leakage(audit):
    rows = [
        ("SVM bản đầu,\nchia ngẫu nhiên sau khi tăng cường", audit["original"]["acc"], MID),
        ("SVM bản đầu,\ncâu chưa từng thấy", audit["unseen_aug_train"]["acc"], MID),
        ("Pipeline mới (Logistic Regression),\ncâu chưa từng thấy", audit["unseen_new_pipeline"]["acc"], GOOD),
    ]
    fig, ax = plt.subplots(figsize=(8.6, 2.7), layout="constrained")
    for y, (_, v, c) in enumerate(rows[::-1]):
        ax.barh(y, v, color=c, height=0.58)
        ax.text(v + 0.008, y, f"{vn(v * 100)}%", va="center", fontweight="bold")
    ax.set(xlim=(0, 0.8), xticks=[], yticks=range(3), yticklabels=[r[0] for r in rows[::-1]])
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    seen = audit["original"]["seen_in_train_clean"]
    fig.suptitle(f"{seen:.0%} câu test cũ đã có trong tập train, nên điểm bản đầu cao hơn thực tế",
                 x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "leakage")


def label_noise(df):
    texts = ["ok", "tốt", "good", "hay", "rất hay", "tuyệt vời", "rất tốt", "very good"]
    fig, ax = plt.subplots(figsize=(8.6, 3.7), layout="constrained")
    for y, t in enumerate(texts[::-1]):
        d = df.loc[(df["norm"] == t) & (df.Lesson_Quality > 0), "Lesson_Quality"]
        left = 0
        for k, c in enumerate(LEVEL, 1):
            p = (d == k).mean()
            ax.barh(y, p, left=left, color=c, height=0.68, edgecolor="white", linewidth=1.4)
            if p > 0.07:
                ax.text(left + p / 2, y, f"{p:.0%}", ha="center", va="center", fontsize=9, color="white" if k in (1, 5) else INK)
            left += p
        ax.text(1.015, y, f"{len(d):,} lần".replace(",", "."), va="center", color=SOFT, fontsize=9)
    ax.set(xlim=(0, 1), xticks=[], yticks=range(len(texts)), yticklabels=[f"“{t}”" for t in texts[::-1]])
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in LEVEL]
    fig.legend(handles, [f"Điểm {k}" for k in range(1, 6)], loc="outside lower left", ncols=5, frameon=False)
    fig.suptitle("Cùng một câu nhưng được gán điểm khác nhau (khía cạnh Bài học)", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "label_noise")


def model_comparison(runs):
    order = sorted(runs, key=lambda n: runs[n]["test"]["overall"]["macro_f1_3"])
    panels = [("macro_f1_3", "F1 trung bình, 3 mức"), ("acc3", "Đúng 3 mức"), ("acc5", "Đúng 5 mức")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 0.42 * len(order) + 1.3), sharey=True, layout="constrained")
    for ax, (k, title) in zip(axes, panels):
        vals = [runs[n]["test"]["overall"][k] for n in order]
        best = max(vals)
        for y, (n, v) in enumerate(zip(order, vals)):
            ax.barh(y, v, height=0.62, color=MID if n == "Majority" else GOOD if v == best else GOOD2)
            ax.text(v + 0.012, y, vn(v * 100), va="center", fontsize=9.5, fontweight="bold" if v == best else "normal")
        ax.set(title=title, xlim=(0, 1.05), xticks=[], yticks=range(len(order)), yticklabels=[NAMES.get(n, n) for n in order])
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.tick_params(length=0)
    save(fig, "model_comparison")


def confusion(runs, test):
    best = max(runs, key=lambda n: runs[n]["test"]["overall"]["macro_f1_3"])
    pred = np.load(REPORT_DIR / "runs" / f"{best}.npy").argmax(-1)
    cmap = LinearSegmentedColormap.from_list("ink", ["#ffffff", "#c9bfec", GOOD, "#2f1f6e"])
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.1), sharey=True, layout="constrained")
    names = ["không nhắc", *"12345"]
    for i, (ax, a) in enumerate(zip(axes, ASPECTS)):
        cm = np.zeros((6, 6))
        np.add.at(cm, (test[a].values, pred[:, i]), 1)
        n = cm.sum(1, keepdims=True)
        r = cm / np.maximum(n, 1)
        ax.imshow(r, cmap=cmap, vmin=0, vmax=1)
        for t in range(6):
            for p in range(6):
                if r[t, p] >= 0.01:
                    ax.text(p, t, f"{r[t, p]:.0%}", ha="center", va="center", fontsize=8.5, color="white" if r[t, p] > 0.42 else INK)
        ax.set(title=ASPECT_VI[a], xticks=range(6), yticks=range(6), yticklabels=names, xlabel="Mô hình đoán")
        ax.set_xticklabels(["không\nnhắc", *"12345"])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_ylabel("Nhãn thật")
    fig.suptitle(f"{NAMES.get(best, best)}: tỷ lệ dự đoán trong từng nhãn thật", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "confusion_matrix")


def training_curves(runs):
    names = [n for n in runs if runs[n].get("history")]
    if not names:
        return
    fig, axes = plt.subplots(1, len(names), figsize=(3.1 * len(names), 2.9), sharey=True, layout="constrained", squeeze=False)
    for ax, n in zip(axes[0], names):
        h = runs[n]["history"]
        x = [r["epoch"] for r in h]
        ax.plot(x, [r["macro_f1_5"] for r in h], color=GOOD, lw=2, marker="o", ms=5)
        b = max(h, key=lambda r: r["macro_f1_5"])
        ax.annotate(vn(b["macro_f1_5"] * 100), (b["epoch"], b["macro_f1_5"]), xytext=(0, 8), textcoords="offset points", ha="center", fontweight="bold")
        ax.set(title=n, xticks=x, xlabel="Epoch")
        ax.grid(axis="y", color=LINE, lw=0.8)
        ax.margins(y=0.2, x=0.12)
    axes[0][0].set_ylabel("Macro F1, 5 mức (validation)")
    save(fig, "training_curves")


if __name__ == "__main__":
    df = load_labeled()
    _, _, test = split_by_text(df)
    audit = json.loads((REPORT_DIR / "audit.json").read_text(encoding="utf-8"))
    files = sorted((REPORT_DIR / "runs").glob("*.json"))
    runs = {r["name"]: r for r in (json.loads(f.read_text(encoding="utf-8")) for f in files)}
    label_distribution(df)
    app_sentiment(df)
    leakage(audit)
    label_noise(df)
    model_comparison(runs)
    confusion(runs, test)
    training_curves(runs)
    print("Đã vẽ:", *sorted(p.name for p in FIGURE_DIR.glob("*.png")))
