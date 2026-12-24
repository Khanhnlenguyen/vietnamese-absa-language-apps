"""Vẽ toàn bộ biểu đồ trong reports/figures từ dữ liệu và kết quả đã lưu."""

import json
import sys
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import APP_NAMES, ASPECT_VI, ASPECTS, FIGURE_DIR, REPORT_DIR, WEB_DIR  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402


def web_fonts():
    """Dùng phông Lexend của trang web. Matplotlib không đọc được woff2 nên phải đổi sang ttf tạm."""
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer

        folder = Path(tempfile.gettempdir()) / "absa-fonts"
        folder.mkdir(exist_ok=True)
        for part, family in (("latin", "Lexend"), ("vietnamese", "Lexend Viet")):
            for weight, style, axis in ((400, "Regular", 400), (700, "Bold", 620)):
                font = instancer.instantiateVariableFont(TTFont(WEB_DIR / f"fonts/lexend-{part}-wght-normal.woff2"), {"wght": axis})
                font["name"].names = []
                for i, text in ((1, family), (2, style), (4, f"{family} {style}"), (6, f"{family.replace(' ', '')}-{style}")):
                    font["name"].setName(text, i, 3, 1, 0x409)
                    font["name"].setName(text, i, 1, 0, 0)
                font["OS/2"].usWeightClass, font["head"].macStyle, font.flavor = weight, int(weight == 700), None
                font.save(folder / f"{part}{weight}.ttf")
                font_manager.fontManager.addfont(folder / f"{part}{weight}.ttf")
        return ["Lexend", "Lexend Viet", "DejaVu Sans"]
    except ImportError:  # thiếu brotli hoặc fonttools thì dùng phông mặc định
        return ["DejaVu Sans"]


INK, SOFT, LINE = "#2c2060", "#625b85", "#d9dcf0"
BAD, BAD2, MID, GOOD2, GOOD = "#c22f45", "#e59aa6", "#c9cad6", "#a897de", "#5b3fb5"
LEVEL = [BAD, BAD2, MID, GOOD2, GOOD]
plt.rcParams.update({
    "font.family": web_fonts(), "font.size": 10.5, "text.color": INK, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": LINE, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlecolor": INK, "figure.dpi": 160, "savefig.bbox": "tight", "savefig.pad_inches": 0.25,
})
NAMES = {"Majority": "Luôn đoán lớp đông nhất", "LogReg": "Logistic Regression", "LinearSVM": "Linear SVM",
         "Student": "Bản chưng cất (trên web)"}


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
        ("Đặc trưng mới (Logistic Regression),\ncâu chưa từng thấy", audit["unseen_new_pipeline"]["acc"], GOOD),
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


def quarters(obs):
    names = sorted({f"{m[:4]}-{(int(m[5:]) + 2) // 3}" for m in obs["months"]})
    at = [names.index(f"{m[:4]}-{(int(m[5:]) + 2) // 3}") for m in obs["months"]]
    return names, lambda a: np.bincount(at, a, len(names))


def observatory_heatmap(obs):
    names, group = quarters(obs)
    apps = sorted(obs["apps"].values(), key=lambda a: sum(a["low"]) / a["n"], reverse=True)
    grid = np.full((len(apps), len(names)), np.nan)
    for r, a in enumerate(apps):
        n, low = group(a["month"]), group(a["low"])
        ok = n >= 20
        grid[r, ok] = low[ok] / n[ok]
    cmap = LinearSegmentedColormap.from_list("red", ["#f6f5fb", BAD2, BAD])
    cmap.set_bad("white")
    fig, ax = plt.subplots(figsize=(11, 5.6), layout="constrained")
    im = ax.pcolormesh(grid, cmap=cmap, vmin=0, vmax=0.4, edgecolors="white", linewidth=1.6)
    index = {id_: a["name"] for id_, a in obs["apps"].items()}
    order = [a["name"] for a in apps]
    for e in obs["events"]:
        q = names.index(f"{e['month'][:4]}-{(int(e['month'][5:]) + 2) // 3}")
        ax.plot(q + 0.5, order.index(index[e["app"]]) + 0.5, "o", ms=5.5, color=INK, mec="white", mew=1.4)
    ax.invert_yaxis()
    ax.set(yticks=np.arange(len(apps)) + 0.5, yticklabels=order, xticks=np.arange(0, len(names), 4) + 0.5,
           xticklabels=[n[:4] for n in names[::4]])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    bar = fig.colorbar(im, ax=ax, shrink=0.4, aspect=14, ticks=[0, 0.2, 0.4], pad=0.01)
    bar.ax.set_yticklabels(["0%", "20%", "≥40%"])
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0)
    fig.suptitle("Tỷ lệ đánh giá 1–2 sao theo quý. Chấm đen là đợt chê bất thường", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "observatory_heatmap")


def biggest_event(obs):
    a = obs["apps"]["com.quizlet.quizletandroid"]
    n, low = np.array(a["month"]), np.array(a["low"])
    p = np.where(n >= 20, low / np.maximum(n, 1), np.nan)
    fig, ax = plt.subplots(figsize=(11, 3), layout="constrained")
    ax.plot(p, color=GOOD, lw=2)
    i = obs["months"].index("2022-08")
    ax.annotate(f"Tháng 8/2022: {p[i]:.0%}\nngười dùng đòi quay lại bản cũ", (i, p[i]), xytext=(12, -8), textcoords="offset points", va="top", fontweight="bold")
    ax.set(xticks=range(0, len(n), 12), xticklabels=[m[:4] for m in obs["months"][::12]], ylim=(0, 0.8), yticks=[0, 0.2, 0.4, 0.6, 0.8])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    fig.suptitle("Quizlet: tỷ lệ 1–2 sao theo tháng", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "event_quizlet")


def complaint_topics(obs):
    """Mỗi cột là một app, ô khoanh viền là lý do bị chê nhiều nhất của app đó."""
    topics, apps = obs["topics"], sorted(obs["apps"].values(), key=lambda a: sum(a["low"]) / a["n"], reverse=True)
    share = np.array([[sum(a["topics"][t]) / sum(a["bad"]) for a in apps] for t in topics])
    order = np.argsort(-share.mean(1))
    share, names = share[order], [list(topics.values())[i] for i in order]
    top = share.argmax(0)
    cmap = LinearSegmentedColormap.from_list("red", ["#f8f7fc", BAD2, BAD])
    fig, ax = plt.subplots(figsize=(12, 5.4), layout="constrained")
    ax.pcolormesh(share, cmap=cmap, vmin=0, vmax=0.4, edgecolors="white", linewidth=2)
    for c in range(len(apps)):
        for r in range(len(names)):
            if share[r, c] >= 0.08 or r == top[c]:
                ax.text(c + 0.5, r + 0.5, f"{share[r, c]:.0%}", ha="center", va="center", fontsize=9,
                        color="white" if share[r, c] > 0.27 else INK, fontweight="bold" if r == top[c] else "normal")
        ax.add_patch(plt.Rectangle((c + 0.06, top[c] + 0.06), 0.88, 0.88, fill=False, ec=INK, lw=1.8))
    ax.invert_yaxis()
    ax.set(yticks=np.arange(len(names)) + 0.5, yticklabels=names, xticks=np.arange(len(apps)) + 0.5)
    ax.set_xticklabels([a["name"] for a in apps], rotation=38, ha="right", rotation_mode="anchor")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    n = np.bincount(top, minlength=len(names))
    a, b = np.argsort(-n)[:2]
    fig.suptitle(f"“{names[a]}” là lý do bị chê nhiều nhất ở {n[a]} app, “{names[b]}” ở {n[b]} app", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "complaint_topics")


def report_cards(obs):
    """Điểm ba môn của từng app trên thang 10, cùng cách tính với trang học bạ."""
    apps = sorted(obs["apps"].values(), key=lambda a: sum(a["grade"][k][8][0] for k in ASPECTS))
    fig, ax = plt.subplots(figsize=(11, 6.4), layout="constrained")
    ax.axvspan(2, 5, color="#fbeef0", zorder=0)
    ax.text(4.94, len(apps) - 0.35, "dưới trung bình", ha="right", fontsize=9.5, color=BAD)
    for y, a in enumerate(apps):
        v = [a["grade"][k][8][0] * 2 for k in ASPECTS]
        ax.plot([min(v), max(v)], [y, y], color=MID, lw=2, zorder=1)
        for x, color in zip(v, (GOOD, INK, BAD)):
            ax.scatter(x, y, s=85, color=color, ec="white", lw=1.4, zorder=2)
        ax.text(v[2] - 0.13, y, vn(v[2]), ha="right", va="center", fontsize=9.5, color=BAD, fontweight="bold")
    handles = [plt.Line2D([], [], marker="o", ls="", ms=8, color=c) for c in (GOOD, INK, BAD)]
    fig.legend(handles, [ASPECT_VI[a] for a in ASPECTS], loc="outside lower left", ncols=3, frameon=False)
    ax.set(xlim=(2.8, 9.4), ylim=(-0.7, len(apps) + 0.1), yticks=range(len(apps)), yticklabels=[a["name"] for a in apps], xticks=range(3, 10))
    ax.grid(axis="x", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    low = sum(round(a["grade"]["Cost"][8][0] * 2 + 1e-9, 1) < 5 for a in apps)
    fig.suptitle(f"Học bạ cả lớp: {low} trên {len(apps)} app dưới 5 điểm môn Chi phí", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "report_cards")


EVENT_LABEL = {  # lý do đọc được trong chính các bình luận của tháng đó; vị trí nhãn để không đè nhau
    ("com.quizlet.quizletandroid", "2022-08"): ("chế độ học quen thuộc chuyển sang trả phí", 10, 0),
    ("com.duolingo", "2022-04"): ("trào lưu chú cú", 0, 34),
    ("com.duolingo", "2022-11"): ("giao diện mới", 9, 0),
    ("com.duolingo", "2025-10"): ("trái tim đổi thành năng lượng", 9, 0),
    ("me.mycake", "2021-08"): ("ra Cake Plus", 8, -9),
    ("com.lingodeer", "2021-04"): ("65 đánh giá thấp trong một ngày", -9, 5),
    ("com.earlystart.android.monkeyjunior", "2021-10"): ("phiên bản 3.0", -9, 3),
}


def event_timeline(obs):
    fig, ax = plt.subplots(figsize=(13, 5), layout="constrained")
    for e in obs["events"]:
        x, name = obs["months"].index(e["month"]), obs["apps"][e["app"]]["name"]
        note = EVENT_LABEL.get((e["app"], e["month"]))
        color = BAD if note else BAD2
        ax.plot([x, x], [e["before"], e["after"]], color=color, lw=2.2, solid_capstyle="round")
        ax.scatter(x, e["before"], s=26, color="white", ec=color, lw=1.6, zorder=3)
        ax.scatter(x, e["after"], s=40 + e["low"] * 0.32, color=color, ec="white", lw=1.4, zorder=3)
        if note:
            text, dx, dy = note
            side = "left" if dx > 0 else "right" if dx else "center"
            dx += np.sign(dx) * (8 if e["low"] > 500 else 0)
            for words, down, style in ((name, 5, dict(fontweight="bold", fontsize=10)), (text, -8, dict(fontsize=9, color=SOFT))):
                ax.annotate(words, (x, e["after"]), xytext=(dx, dy + down), textcoords="offset points", ha=side, va="center", **style)
    ax.set(xlim=(-2.5, len(obs["months"]) + 8), ylim=(0, 0.8), xticks=range(0, len(obs["months"]), 12), xticklabels=[m[:4] for m in obs["months"][::12]], yticks=[0, 0.2, 0.4, 0.6, 0.8])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    fig.suptitle(f"{len(obs['events'])} đợt người dùng nổi giận: tỷ lệ 1–2 sao trước đó (vòng rỗng) và trong tháng (chấm đặc)", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "event_timeline")


def hidden_complaints(obs):
    v = obs["validation"]
    fig, ax = plt.subplots(figsize=(8.6, 2.9), layout="constrained")
    for y, s in enumerate(("1", "2", "3", "4", "5")):
        r = v["by_stars"][s]
        ax.barh(y, r["complaint"], height=0.62, color=BAD if int(s) >= 4 else BAD2)
        ax.text(r["complaint"] + 0.01, y, f"{r['complaint']:.0%}", va="center", fontweight="bold")
        ax.text(1.0, y, f"{r['n']:,} bình luận".replace(",", "."), va="center", ha="right", color=SOFT, fontsize=9)
    ax.set(xlim=(0, 1), xticks=[], yticks=range(5), yticklabels=[f"{s} sao" for s in range(1, 6)])
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    fig.suptitle(f"{v['hidden']['of_all_complaints']:.0%} lời chê nằm trong đánh giá 4–5 sao", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "hidden_complaints")


def reliability(errors):
    """Trái: tỷ lệ đúng theo loại câu. Phải: mức chắc chắn so với tỷ lệ đúng thật."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.2), layout="constrained", gridspec_kw={"width_ratios": [1.35, 1]})
    names = list(errors["slices"])[::-1]
    for y, name in enumerate(names):
        r = errors["slices"][name]
        lo, hi = r["ci95"]
        left.barh(y, r["acc3"], height=0.6, color=GOOD2 if "bỏ hết dấu" in name else GOOD)
        left.plot([lo, hi], [y, y], color=INK, lw=1.4)
        left.text(max(hi, r["acc3"]) + 0.012, y, f"{r['acc3']:.0%}", va="center", fontweight="bold")
    left.set(xlim=(0, 1), xticks=[], yticks=range(len(names)), yticklabels=names, title="Tỷ lệ xếp đúng ba nhóm tệ, bình thường, tốt")
    left.spines[["left", "bottom"]].set_visible(False)
    left.tick_params(length=0)
    b = np.array(errors["calibration"]["Student"]["bins"])
    right.plot([0.2, 1], [0.2, 1], color=SOFT, lw=1, ls=(0, (2, 3)))
    right.scatter(b[:, 0], b[:, 1], s=60 + 1100 * b[:, 2], color=GOOD, alpha=0.85, lw=0)
    ticks = [0.2, 0.4, 0.6, 0.8, 1]
    right.set(xlim=(0.18, 1.04), ylim=(0.18, 1.06), xticks=ticks, yticks=ticks, xlabel="Mô hình chắc bao nhiêu", ylabel="Đúng bao nhiêu",
              title=f"Lệch trung bình {vn(errors['calibration']['Student']['ece'] * 100)} điểm phần trăm")
    for axis in (right.xaxis, right.yaxis):
        axis.set_major_formatter(lambda v, _: f"{v:.0%}")
    right.grid(color=LINE, lw=0.8)
    right.set_axisbelow(True)
    right.spines[["left", "bottom"]].set_visible(False)
    right.tick_params(length=0)
    fig.suptitle("Câu nào dễ bị chấm sai, và mức chắc chắn có đáng tin không", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "reliability")


if __name__ == "__main__":
    df = load_labeled()
    _, _, test = split_by_text(df)
    audit = json.loads((REPORT_DIR / "audit.json").read_text(encoding="utf-8"))
    files = sorted((REPORT_DIR / "runs").glob("*.json"))
    runs = {r["name"]: r for r in (json.loads(f.read_text(encoding="utf-8")) for f in files)}
    runs["Student"]["test"] = json.loads((REPORT_DIR / "web_model.json").read_text(encoding="utf-8"))  # bản đã nén trên web
    label_distribution(df)
    app_sentiment(df)
    leakage(audit)
    label_noise(df)
    model_comparison(runs)
    confusion(runs, test)
    training_curves(runs)
    reliability(json.loads((REPORT_DIR / "errors.json").read_text(encoding="utf-8")))
    observatory = REPORT_DIR / "observatory.json"
    if observatory.exists():
        obs = json.loads(observatory.read_text(encoding="utf-8"))
        observatory_heatmap(obs)
        biggest_event(obs)
        hidden_complaints(obs)
        complaint_topics(obs)
        report_cards(obs)
        event_timeline(obs)
    print("Đã vẽ:", *sorted(p.name for p in FIGURE_DIR.glob("*.png")))
