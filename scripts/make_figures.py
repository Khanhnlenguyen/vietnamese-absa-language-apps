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


INK, SOFT, LINE, IDLE = "#0f2742", "#4a5f78", "#d3e2f0", "#b4c5d6"
BAD, BAD2, MID, GOOD2, GOOD = "#d62828", "#f58549", "#f7c948", "#6db3f2", "#0b63ce"
GREEN, HEAT = "#0e9467", ["#fff3e8", BAD2, BAD]
LEVEL = [BAD, BAD2, MID, GOOD2, GOOD]
plt.rcParams.update({
    "font.family": web_fonts(), "font.size": 10.5, "text.color": INK, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": LINE, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlecolor": INK, "figure.dpi": 180, "savefig.bbox": "tight", "savefig.pad_inches": 0.25,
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
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.1), sharey=True, layout="constrained")
    for ax, a in zip(axes, ASPECTS):
        n = np.bincount(df[a], minlength=6)
        ax.bar(range(6), n, color=["#dbe5ee", *LEVEL], width=0.72)
        for i, v in enumerate(n):
            ax.text(i, v + 350, f"{v:,}".replace(",", "."), ha="center", fontsize=9)
        ax.set(title=ASPECT_VI[a], xticks=range(6), xticklabels=["không\nnhắc", *"12345"], yticks=[])
        ax.spines["left"].set_visible(False)
        ax.tick_params(length=0)
    fig.suptitle("Phần lớn bình luận khen bài học và ứng dụng, rất ít người nói về chi phí",
                 x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "label_distribution")


def app_sentiment(df):
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.4), sharey=True, layout="constrained")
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
        ("SVM bản đầu,\nchia ngẫu nhiên sau khi tăng cường", audit["original"]["acc"], IDLE),
        ("SVM bản đầu,\ncâu chưa từng thấy", audit["unseen_aug_train"]["acc"], IDLE),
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
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 0.42 * len(order) + 1.3), sharey=True, layout="constrained")
    for ax, (k, title) in zip(axes, panels):
        vals = [runs[n]["test"]["overall"][k] for n in order]
        best = max(vals)
        for y, (n, v) in enumerate(zip(order, vals)):
            ax.barh(y, v, height=0.62, color=IDLE if n == "Majority" else GOOD if v == best else GOOD2)
            ax.text(v + 0.012, y, vn(v * 100), va="center", fontsize=9.5, fontweight="bold" if v == best else "normal")
        ax.set(title=title, xlim=(0, 1.05), xticks=[], yticks=range(len(order)), yticklabels=[NAMES.get(n, n) for n in order])
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.tick_params(length=0)
    save(fig, "model_comparison")


def confusion(runs, test):
    best = max(runs, key=lambda n: runs[n]["test"]["overall"]["macro_f1_3"])
    pred = np.load(REPORT_DIR / "runs" / f"{best}.npy").argmax(-1)
    cmap = LinearSegmentedColormap.from_list("ink", ["#ffffff", "#b9dcfa", GOOD, "#083a7a"])
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 4.6), sharey=True, layout="constrained")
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
    axes[0][0].yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}")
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
    cmap = LinearSegmentedColormap.from_list("red", HEAT)
    cmap.set_bad("white")
    fig, ax = plt.subplots(figsize=(10, 5.6), layout="constrained")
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
    fig, ax = plt.subplots(figsize=(10, 3), layout="constrained")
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
    cmap = LinearSegmentedColormap.from_list("red", HEAT)
    fig, ax = plt.subplots(figsize=(10.6, 5.4), layout="constrained")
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
    fig, ax = plt.subplots(figsize=(10, 6.4), layout="constrained")
    ax.axvspan(2, 5, color="#fdecea", zorder=0)
    ax.text(4.94, len(apps) - 0.15, "dưới trung bình", ha="right", fontsize=9.5, color=BAD)
    for y, a in enumerate(apps):
        v = [a["grade"][k][8][0] * 2 for k in ASPECTS]
        ax.plot([min(v), max(v)], [y, y], color=IDLE, lw=2, zorder=1)
        for x, color in zip(v, (GOOD, GREEN, BAD)):
            ax.scatter(x, y, s=85, color=color, ec="white", lw=1.4, zorder=2)
        ax.text(v[2] - 0.13, y, vn(v[2]), ha="right", va="center", fontsize=9.5, color=BAD, fontweight="bold")
    handles = [plt.Line2D([], [], marker="o", ls="", ms=8, color=c) for c in (GOOD, GREEN, BAD)]
    fig.legend(handles, [ASPECT_VI[a] for a in ASPECTS], loc="outside lower left", ncols=3, frameon=False)
    ax.set(xlim=(2.8, 9.4), ylim=(-0.7, len(apps) + 0.5), yticks=range(len(apps)), yticklabels=[a["name"] for a in apps], xticks=range(3, 10))
    ax.grid(axis="x", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    low = sum(round(a["grade"]["Cost"][8][0] * 2 + 1e-9, 1) < 5 for a in apps)
    fig.suptitle(f"Học bạ cả lớp: {low} trên {len(apps)} app dưới 5 điểm môn Chi phí", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "report_cards")


EVENT_LABEL = {  # lý do đọc được trong chính các bình luận của tháng đó; vị trí nhãn để không đè nhau
    ("com.quizlet.quizletandroid", "2022-08"): ("chế độ học quen thuộc chuyển sang trả phí", 10, 0),
    ("com.duolingo", "2022-04"): ("chú cú", 0, 34),
    ("com.duolingo", "2022-11"): ("giao diện mới", 9, 0),
    ("com.duolingo", "2025-10"): ("trái tim đổi thành năng lượng", 9, 0),
    ("me.mycake", "2021-08"): ("gói Plus", 8, -9),
    ("com.lingodeer", "2021-04"): ("65 đánh giá thấp trong một ngày", -9, 5),
    ("com.earlystart.android.monkeyjunior", "2021-10"): ("phiên bản 3.0", -9, 3),
}


def event_timeline(obs):
    fig, ax = plt.subplots(figsize=(11.2, 5), layout="constrained")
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
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.2), layout="constrained", gridspec_kw={"width_ratios": [1.35, 1]})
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


def years(a):
    """Cộng dồn chuỗi theo tháng thành theo năm."""
    return np.add.reduceat(np.asarray(a), range(0, len(a), 12))


def lines_by_year(ax, series, color, fmt, label=True):
    """Mỗi app một nét mảnh, trung bình là nét đậm có ghi số ở hai đầu."""
    x = np.arange(series.shape[1])
    ax.plot(x, series.T, color=IDLE, lw=1, alpha=0.75)
    mean = np.nanmean(series, 0)
    ax.plot(x, mean, color=color, lw=3, marker="o", ms=5, mec="white", mew=1.2)
    for i, side in ((0, -1), (len(x) - 1, 1)):
        ax.annotate(fmt(mean[i]), (i, mean[i]), xytext=(side * 8, 0), textcoords="offset points", va="center",
                    ha="left" if side > 0 else "right", fontweight="bold", color=INK, fontsize=11 if label else 10)
    ax.set_xlim(-1.3, len(x) + 0.3)
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    return mean


def yearly_trends(obs):
    names = [m[:4] for m in obs["months"][::12]]
    apps = [a for a in obs["apps"].values() if years(a["month"]).min() >= 50]
    n = np.array([years(a["month"]) for a in apps])
    cost = np.array([years(a["aspects"]["Cost"]["said"]) for a in apps]) / n
    low = np.array([years(a["low"]) for a in apps]) / n
    grade = np.array([[g[0] * 2 if g[0] else np.nan for g in a["grade"]["Cost"][:8]] for a in apps], float)
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.9), layout="constrained")
    pct = lambda v, _=None: f"{v:.0%}"  # noqa: E731
    for ax, data, color, title, f in ((axes[0], cost, GOOD, "Bình luận nhắc tới chi phí", pct), (axes[1], low, BAD, "Bình luận cho 1–2 sao", pct),
                                      (axes[2], grade, BAD2, "Điểm môn Chi phí, thang 10", lambda v, _=None: vn(v))):
        lines_by_year(ax, data, color, f)
        ax.set(title=title, xticks=range(0, len(names), 2), xticklabels=names[::2])
        ax.yaxis.set_major_formatter(f if f is pct else (lambda v, _: f"{v:.0f}"))
    axes[0].set(ylim=(0, 0.42), yticks=[0, 0.1, 0.2, 0.3, 0.4])
    axes[1].set(ylim=(0, 0.55), yticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5])
    axes[2].set(ylim=(2.5, 7.5), yticks=[3, 4, 5, 6, 7])
    fig.suptitle(f"Trung bình của {len(apps)} app có mặt từ 2019 (nét đậm), mỗi nét mảnh là một app", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "yearly_trends")


def topic_trends(obs):
    """Tỷ lệ lời chê có nhắc từng chủ đề, chỉ lấy app năm nào cũng có từ 20 lời chê trở lên."""
    names = [m[:4] for m in obs["months"][::12]]
    apps = [a for a in obs["apps"].values() if years(a["bad"]).min() >= 20]
    share = {t: np.array([years(a["topics"][t]) / years(a["bad"]) for a in apps]).mean(0) for t in obs["topics"]}
    order = sorted(share, key=lambda t: share[t][-1] - share[t][0], reverse=True)
    fig, axes = plt.subplots(2, 6, figsize=(11.2, 4.7), sharex=True, sharey=True, layout="constrained")
    for ax, t in zip(axes.flat, order):
        s, up = share[t], share[t][-1] - share[t][0]
        color = BAD if up >= 0.03 else GOOD if up <= -0.03 else SOFT
        ax.fill_between(range(len(s)), s, color=color, alpha=0.14, lw=0)
        ax.plot(s, color=color, lw=2.4)
        ax.plot(len(s) - 1, s[-1], "o", color=color, ms=6, mec="white", mew=1.2)
        for i, near, side in ((0, s[:3], "left"), (len(s) - 1, s[-3:], "right")):
            ax.annotate(f"{s[i]:.0%}", (i, max(near)), xytext=(0, 10), textcoords="offset points", ha=side, fontweight="bold", fontsize=10)
        ax.set_title(obs["topics"][t], fontsize=10.5)
        ax.set(xticks=[0, len(s) - 1], xticklabels=[names[0], names[-1]], yticks=[], ylim=(0, 0.37), xlim=(-0.3, len(s) - 0.7))
        ax.spines["left"].set_visible(False)
        ax.tick_params(length=0, labelbottom=True)
    axes.flat[-1].axis("off")
    axes.flat[-1].text(0, 0.95, f"Tính trên {len(apps)} app\ncó đủ lời chê ở mọi năm,\nmỗi app nặng như nhau.\n\nĐỏ: tăng từ 3 điểm %\nXanh: giảm từ 3 điểm %",
                       transform=axes.flat[-1].transAxes, va="top", fontsize=9.5, color=SOFT, linespacing=1.5)
    a, b = share["price"], share["bug"]
    fig.suptitle(f"Lời chê chuyện phải trả tiền tăng từ {a[0]:.0%} lên {a[-1]:.0%}, chuyện lỗi giảm từ {b[0]:.0%} xuống {b[-1]:.0%}",
                 x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "topic_trends")


def review_volume(obs):
    names, group = quarters(obs)
    duo = group(obs["apps"]["com.duolingo"]["month"])
    rest = sum(group(a["month"]) for k, a in obs["apps"].items() if k != "com.duolingo")
    fig, ax = plt.subplots(figsize=(10.6, 3.6), layout="constrained")
    x = np.arange(len(names))
    ax.bar(x, rest, width=0.8, color=GOOD2, label="19 app còn lại", edgecolor="white", lw=0.8)
    ax.bar(x, duo, bottom=rest, width=0.8, color=GOOD, label="Duolingo", edgecolor="white", lw=0.8)
    ax.set(xticks=x[::4], xticklabels=[n[:4] for n in names[::4]], xlim=(-0.7, len(x) - 0.3), ylim=(0, 39500), yticks=range(0, 40000, 10000))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(loc="upper left", frameon=False, ncols=2)
    fig.suptitle(f"{obs['total']:,} bình luận theo quý, Duolingo chiếm {duo.sum() / obs['total']:.0%}".replace(",", ".", 1), x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "review_volume")


def stars_check(obs):
    """Mô hình chưa từng thấy số sao, nên số sao là bài kiểm tra độc lập."""
    v = obs["validation"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained", gridspec_kw={"width_ratios": [1, 1.25]})
    mean = [v["by_stars"][str(s)]["mean"] for s in range(1, 6)]
    left.bar(range(1, 6), mean, width=0.68, color=LEVEL)
    for s, m in enumerate(mean, 1):
        left.text(s, m + 0.08, vn(m), ha="center", fontweight="bold")
    left.set(title="Điểm trung bình mô hình chấm", xticks=range(1, 6), xticklabels=[f"{s} sao" for s in range(1, 6)], yticks=[], ylim=(0, 5))
    left.spines["left"].set_visible(False)
    apps = list(obs["apps"].values())
    x = np.array([np.dot(a["stars"], range(1, 6)) / sum(a["stars"]) for a in apps])
    y = np.array([np.mean([a["grade"][k][8][0] * 2 for k in ASPECTS]) for a in apps])
    right.scatter(x, y, s=70, color=GOOD, ec="white", lw=1.4, zorder=3)
    side = {"Duolingo": (9, -2), "HelloTalk": (9, 0), "Monkey Junior": (9, 0), "Mazii": (9, 0), "Cake": (0, 11), "Babilala": (9, 0)}
    for a, p, q in zip(apps, x, y):
        if a["name"] in side:
            dx, dy = side[a["name"]]
            right.annotate(a["name"], (p, q), xytext=(dx, dy), textcoords="offset points", va="center", ha="left" if dx > 0 else "right" if dx else "center", fontsize=9.5)
    right.set(title="Từng app: số sao người dùng cho và điểm học bạ", xlabel="Số sao trung bình", ylabel="Điểm học bạ, thang 10")
    right.xaxis.set_major_formatter(lambda t, _: vn(t))
    right.yaxis.set_major_formatter(lambda t, _: vn(t))
    right.margins(x=0.09, y=0.12)
    right.grid(color=LINE, lw=0.8)
    right.set_axisbelow(True)
    right.spines[["left", "bottom"]].set_visible(False)
    for ax in (left, right):
        ax.tick_params(length=0)
    fig.suptitle(f"Mô hình không được xem số sao, nhưng chấm rất khớp: tương quan giữa 20 app là {vn(np.corrcoef(x, y)[0, 1], 2)}", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "stars_check")


def keywords():
    s = (WEB_DIR / "stats.js").read_text(encoding="utf-8")
    terms = json.loads(s[s.index("{"):s.rindex("}") + 1])["terms"]
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4.8), layout="constrained")
    for ax, a in zip(axes, ASPECTS):
        neg, pos = terms[a]["neg"][:8], terms[a]["pos"][:8]
        top = {-1: max(t[2] for t in neg), 1: max(t[2] for t in pos)}
        for side, words, color in ((-1, neg, BAD), (1, pos, GOOD)):
            for y, (word, _, p) in enumerate(words):
                width = p / top[side]
                ax.barh(-y, side * width, left=side * 0.02, height=0.3, color=color)
                ax.text(side * 0.03, -y + 0.34, word, ha="left" if side > 0 else "right", va="center", fontsize=10.5, fontweight="bold")
                ax.text(side * (width + 0.05), -y, f"{p:.0%}" if p >= 0.095 else f"{vn(p * 100)}%", ha="left" if side > 0 else "right", va="center", fontsize=9, color=SOFT)
        ax.text(-0.03, 1.05, "khi chê", ha="right", color=BAD, fontweight="bold")
        ax.text(0.03, 1.05, "khi khen", ha="left", color=GOOD, fontweight="bold")
        ax.set(title=ASPECT_VI[a], xlim=(-1.3, 1.3), ylim=(-7.5, 1.3), xticks=[], yticks=[])
        ax.spines[:].set_visible(False)
    fig.suptitle("Người ta dùng từ gì khi chê và khi khen", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "keywords")


def experiments(distill):
    """Sáu cách dạy mô hình nhỏ, đo trên câu gốc và trên chính các câu đó khi bỏ hết dấu."""
    rows = [(k, r["test"]["overall"]["acc5"], r["test_no_accents"]["overall"]["acc5"]) for k, r in distill.items()][::-1]
    chosen = "chưng cất, lớp ẩn 24, thêm câu bỏ dấu"
    fig, ax = plt.subplots(figsize=(10, 3.7), layout="constrained")
    for y, (name, a, b) in enumerate(rows):
        if name == chosen:
            ax.axhspan(y - 0.46, y + 0.46, color="#e6f1fd", zorder=0)
        ax.plot([a, b], [y, y], color=IDLE, lw=2.5, zorder=1)
        ax.scatter(b, y, s=90, color=BAD2, ec="white", lw=1.4, zorder=2)
        ax.scatter(a, y, s=90, color=GOOD, ec="white", lw=1.4, zorder=3)
        ax.text(b - 0.006, y, vn(b * 100), ha="right", va="center", fontsize=9.5)
        ax.text(a + 0.006, y, vn(a * 100), ha="left", va="center", fontsize=9.5, fontweight="bold")
    ax.set(yticks=range(len(rows)), yticklabels=[r[0][0].upper() + r[0][1:] + (" (đang dùng)" if r[0] == chosen else "") for r in rows], xlim=(0.45, 0.68), ylim=(-0.6, len(rows) - 0.4), xticks=[0.5, 0.55, 0.6, 0.65])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="x", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    fig.legend([plt.Line2D([], [], marker="o", ls="", ms=8, color=c) for c in (GOOD, BAD2)], ["Câu gốc", "Câu bỏ hết dấu"], loc="outside lower left", ncols=2, frameon=False)
    fig.suptitle("Học thêm câu bỏ dấu giúp mô hình đọc được câu gõ không dấu (đúng 5 mức)", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "experiments")


def size_vs_score(runs):
    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    place = {"Student": (0, 17), "ViSoBERT": (0, 19), "LogReg": (-10, 0), "LinearSVM": (-10, 0), "Bi-GRU": (10, 6), "TextCNN": (0, -17), "Bi-LSTM": (10, -7)}
    for n, (dx, dy) in place.items():
        r = runs[n]
        v, (lo, hi) = r["test"]["overall"]["macro_f1_3"], r["test"]["ci95"]["macro_f1_3"]
        color = GOOD if n == "Student" else BAD2 if n == "ViSoBERT" else IDLE
        x = r["params"]
        ax.scatter(x, v, s=190 if color != IDLE else 90, color=color, ec="white", lw=1.6, zorder=3)
        if color != IDLE:
            ax.plot([x, x], [lo, hi], color=color, lw=2, zorder=2)
        ax.annotate(NAMES.get(n, n), (x, v), xytext=(dx, dy if color == IDLE else 0), textcoords="offset points", ha="left" if dx > 0 else "right" if dx else "center",
                    va="center", fontsize=9.5, color=SOFT) if color == IDLE else ax.annotate(
                    f"{NAMES.get(n, n)}: {vn(v * 100)}", (x, v), xytext=(13, 0), textcoords="offset points", va="center", fontweight="bold")
    ax.set(xscale="log", xlim=(6e4, 9e8), ylim=(0.655, 0.755), xticks=[1e6, 1e7, 1e8], yticks=[0.66, 0.68, 0.7, 0.72, 0.74], xlabel="Số tham số", ylabel="F1 trung bình, 3 mức")
    ax.set_xticklabels(["1 triệu", "10 triệu", "100 triệu"])
    ax.minorticks_off()
    ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}")
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    ratio = runs["ViSoBERT"]["params"] / runs["Student"]["params"]
    fig.suptitle(f"Nhỏ hơn ViSoBERT {ratio:.0f} lần mà điểm vẫn ngang (vạch đứng là khoảng tin cậy 95%)", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "size_vs_score")


def aspect_scores(runs):
    order = ["Majority", "TextCNN", "Bi-LSTM", "LinearSVM", "Bi-GRU", "LogReg", "ViSoBERT", "Student"]
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.9), sharey=True, layout="constrained")
    for ax, a in zip(axes, ASPECTS):
        r = [runs[n]["test"]["aspects"][a] for n in order]
        best = max(x["macro_f1_3"] for x in r)
        for y, (n, x) in enumerate(zip(order, r)):
            f = x["macro_f1_3"]
            ax.barh(y, f, height=0.62, color=IDLE if n == "Majority" else GOOD if f == best else GOOD2)
            ax.text(f + 0.012, y, vn(f * 100), va="center", fontsize=9.5, fontweight="bold" if f == best else "normal")
        ax.set(xlim=(0, 0.86), xticks=[], yticks=range(len(order)), yticklabels=[NAMES.get(n, n) for n in order])
        ax.set_title(f"{ASPECT_VI[a]} ({r[0]['support']:,} câu có nhắc)".replace(",", "."))
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.tick_params(length=0)
    fig.suptitle("Khía cạnh nào khó chấm hơn (F1 trung bình, 3 mức)", x=0.01, ha="left", fontweight="bold", fontsize=13)
    save(fig, "aspect_scores")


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
    aspect_scores(runs)
    size_vs_score(runs)
    keywords()
    experiments(json.loads((REPORT_DIR / "distill.json").read_text(encoding="utf-8")))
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
        yearly_trends(obs)
        topic_trends(obs)
        review_volume(obs)
        stars_check(obs)
    print("Đã vẽ:", *sorted(p.name for p in FIGURE_DIR.glob("*.png")))
