"""Tổng hợp bình luận đã chấm thành số liệu cho trang đài quan sát.

Đầu vào:  data/raw/scored.parquet (từ crawl_reviews.py và score_reviews.py)
Đầu ra:   docs/observatory.js, docs/topics.js, reports/observatory.json

Chỉ số liệu tổng hợp và một số trích dẫn ngắn, không kèm tên người viết, được đưa ra ngoài.
"""

import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import ASPECTS, N_CLASSES, OBSERVATORY_APPS, RAW_DIR, REPORT_DIR, WEB_DIR  # noqa: E402
from absa.data import load_labeled  # noqa: E402
from absa.text import normalize  # noqa: E402
from absa.topics import TOPICS, find_topics  # noqa: E402

MIN_MONTH = 40  # số bình luận tối thiểu để xét một tháng
MIN_LOW = 20  # số đánh giá 1-2 sao tối thiểu để ghi nhận một đợt chê
# Ngưỡng xác suất để coi một khía cạnh là bị chê. Ở mức 0,75, đọc 80 câu ngẫu nhiên trong nhóm 4-5 sao
# thì 68 câu (85%) đúng là phàn nàn; ở mức 0,5 tỷ lệ này chỉ khoảng 60% với nhóm 5 sao.
CONFIDENT = 0.75
# Ghi chú viết tay sau khi đọc bình luận của từng đợt.
NOTES = {
    ("com.duolingo", "2022-04"): "Riêng ngày 11/4 có 252 đánh giá 1–2 sao. Nhiều người đùa theo trào lưu chú cú đe dọa ai bỏ học, một số nói thẳng là xem trên TikTok. Đây là một trào lưu mạng nhiều hơn là ứng dụng tệ đi.",
    ("com.duolingo", "2022-11"): "Gần một phần tư đánh giá thấp nhắc tới phiên bản hoặc giao diện mới, hai tháng trước chỉ có 2%. Nhiều người cũng than quảng cáo nhiều hơn và không còn tim vô hạn.",
    ("com.duolingo", "2025-10"): "Duolingo đổi trái tim thành năng lượng, trả lời đúng cũng bị trừ. 39% đánh giá thấp nhắc tới chuyện này, tháng trước chỉ có 10%.",
    ("com.quizlet.quizletandroid", "2022-08"): "Theo người dùng, bản cập nhật chuyển nhiều chế độ học quen thuộc sang trả phí. Rất nhiều người đòi quay lại bản cũ.",
    ("me.mycake", "2021-08"): "Cake ra gói trả phí Cake Plus. Học sinh, sinh viên phản ứng vì trước đó gần như học miễn phí hoàn toàn.",
    ("com.lingodeer", "2021-04"): "Phần lớn đánh giá thấp dồn vào một ngày, và một số người nhắc tới một video TikTok. Nhiều khả năng đây là một làn sóng dìm sao chứ không phải do ứng dụng thay đổi.",
    ("com.earlystart.android.monkeyjunior", "2021-10"): "Phiên bản 3.0 bị phụ huynh chê tải lâu, hay lỗi, và bé kém hứng thú hơn bản cũ.",
}
STOP = set(
    "là thì mà và của các những một cái này kia để cho nó trong với có tôi mình bạn em mọi người được bị đã đang sẽ rất "
    "quá lắm nên cũng như khi ra vào lại còn nữa thôi nha nhé ạ à ứng dụng app học tiếng anh nhưng gì mới phải cứ xong hơi "
    "hết không tại sao rồi thấy đi ơi vậy làm nhiều hay tốt nhà trước lên từ về nào".split()
)
# Trích dẫn không được chứa lời tục, cáo buộc phạm pháp, số điện thoại, liên kết hay quảng cáo rác.
BLOCK = re.compile(
    r"lừa|đảo|lươn|lẹo|cướp|trộm|bịp|scam|đm|dm|vcl|vl|vãi|cc|cl|đéo|địt|lồn|cặc|buồi|ngu|chó|mẹ|óc|shit|fuck|đĩ|chết|cứt|rác|khốn|"
    r"sủa|mé|xạo|l|điểu|chửi|tạo lao|tào|hơi dở|tao|mày|dell|đcm+|dcm+|cmm+|lòn|lìn|má|v|bào|ăn|chộp|giật|bố|phèn|card|mịa|xàm|dỏm|dởm|thằng|con mẹ|vay|com|http|zalo|trung quốc|tàu|sex|gái|hoàng sa|trường sa|"
    r"aqq|mọe|moe|cức|vaiz+|bán (?:số|sđt|thông tin)|qq|del|căc|shit\w*|đb|vch|vkl|đ|quần què|cái quần"
)
BLOCK_ANYWHERE = re.compile(rf"(?<!\w)(?:{BLOCK.pattern})(?!\w)")


def quotable(raw: str, norm: str) -> bool:
    return (
        8 <= len(norm.split()) <= 34 and len(raw) <= 190 and not re.search(r"\d{6,}|@|\.vn|\.com", raw)
        and not BLOCK_ANYWHERE.search(norm) and not BLOCK_ANYWHERE.search(raw.lower())
        and sum(map(str.isalpha, raw)) > 0.7 * len(raw.replace(" ", "")) and raw.upper() != raw and not re.search(r"~|\*\*|lô'n", raw)
        and "\n" not in raw.strip()
    )


def validate(d: pd.DataFrame) -> dict:
    """So sánh điểm mô hình với số sao người viết tự chọn, trên câu không có trong dữ liệu gán nhãn."""
    known = set(load_labeled()["norm"])
    v = d[~d["norm"].isin(known) & (d["n_words"] >= 3) & (d["n_aspect"] > 0)]
    hi_lo = v[v["stars"] != 3]
    out = {
        "n": len(v), "spearman": spearmanr(v["score"], v["stars"]).statistic,
        "auc": roc_auc_score(hi_lo["stars"] >= 4, hi_lo["score"]),
        "by_stars": {
            int(s): {"n": len(g), "mean": g["score"].mean(), "complaint": g["complaint"].mean()}
            for s, g in v.groupby("stars")
        },
    }
    five = v[v["stars"] >= 4]
    out["hidden"] = {
        "n": len(five), "complaints": int(five["complaint"].sum()), "share": five["complaint"].mean(),
        "of_all_complaints": five["complaint"].sum() / v["complaint"].sum(),
    }
    return out


def surprising(now: pd.DataFrame, before: pd.DataFrame, k=5) -> list:
    """Cụm từ tăng mạnh trong lời chê của tháng so với lời chê trước đó."""
    def grams(s):
        w = s.split()
        return {f"{a} {b}" for a, b in zip(w, w[1:]) if a not in STOP and b not in STOP and a != b
                and a.isalpha() and b.isalpha() and not {a, b} & {"emosad", "emosmile"} and not BLOCK.fullmatch(a)
                and not BLOCK.fullmatch(b)}

    a, b = Counter(), Counter()
    for s in now["norm"]:
        a.update(grams(s))
    for s in before["norm"]:
        b.update(grams(s))
    na, nb = len(now), max(len(before), 1)
    score = {t: c * math.log(((c + 0.5) / na) / ((b[t] + 1) / (nb + 2))) for t, c in a.items() if c >= max(4, 0.06 * na)}
    keep: list = []
    for t in sorted(score, key=score.get, reverse=True):
        if score[t] <= 0 or len(keep) == k:
            break
        if not any(set(t.split()) & set(u[0].split()) for u in keep):
            keep.append([t, a[t]])
    return keep


def find_events(d: pd.DataFrame) -> list:
    """Tháng có tỷ lệ 1-2 sao cao bất thường so với sáu tháng trước (kiểm định hai tỷ lệ, z > 4).

    Chỉ ghi nhận khi mức tăng từ 5 điểm phần trăm trở lên và gấp ít nhất 1,5 lần.
    """
    events = []
    for app, g in d.groupby("app"):
        m = g.groupby("month")["low"].agg(["size", "sum"])
        last = None
        for i in range(3, len(m)):
            n, k = m["size"].iloc[i], m["sum"].iloc[i]
            prev = m.iloc[max(0, i - 6) : i]
            N, K = prev["size"].sum(), prev["sum"].sum()
            if n < MIN_MONTH or N < 2 * MIN_MONTH or k < MIN_LOW:
                continue
            p = (K + k) / (N + n)
            z = (k / n - K / N) / math.sqrt(p * (1 - p) * (1 / n + 1 / N) + 1e-12)
            if z < 4 or k / n - K / N < 0.05 or k / n < 1.5 * K / N or (last is not None and i - last <= 3):
                continue
            last = i
            month = m.index[i]
            now = g[(g["month"] == month) & g["low"]]
            old = g[g["month"].isin(prev.index) & g["low"]]
            by_day = now["date"].dt.date.value_counts()
            events.append({
                "low": int(k), "peak": [str(by_day.index[0]), int(by_day.iloc[0])], "note": NOTES.get((app, month)),
                "app": app, "month": month, "n": int(n), "before": K / N, "after": k / n, "z": z,
                "terms": surprising(now, old), "topics": Counter(t for ts in now["topics"] for t in ts).most_common(3),
            })
    return sorted(events, key=lambda e: -e["z"])


def report_card(score, said, year) -> list:
    rows = [(said & (year == y)) for y in range(2019, 2027)] + [said]
    return [[round(float(score[m].mean()), 3) if m.any() else None, int(m.sum())] for m in rows]


def export_topics(apps: dict, total: Counter, n_bad: int):
    """Đưa bộ luật chủ đề sang JavaScript, kèm app hay bị chê nhất về từng chủ đề."""
    out = {}
    for t, (label, pattern) in TOPICS.items():
        share = {a: sum(v["topics"][t]) / sum(v["bad"]) for a, v in apps.items()}
        top = max(share, key=share.get)
        out[t] = {"label": label, "rule": rf"(?<!\S)(?:{pattern})(?!\S)", "share": round(total[t] / n_bad, 4),
                  "mean": round(sum(share.values()) / len(share), 4), "top": top, "topName": apps[top]["name"], "topShare": round(share[top], 4)}
    (WEB_DIR / "topics.js").write_text(
        "globalThis.TOPICS=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")


def main():
    d = pd.read_parquet(RAW_DIR / "scored.parquet")
    d["text"] = d["text"].astype(str)
    d["date"] = pd.to_datetime(d["date"])
    d["month"] = d["date"].dt.strftime("%Y-%m")
    d["norm"] = d["text"].map(normalize)
    spam = d["text"].map(lambda s: bool(re.search(r"vay ?\d|nổ hũ|casino", unicodedata.normalize("NFKC", s).lower())))
    print("bỏ quảng cáo rác:", int(spam.sum()))
    d = d[(d["norm"] != "") & ~spam].reset_index(drop=True)
    d["n_words"] = d["norm"].str.count(" ") + 1
    p = d[[f"{a}_{k}" for a in ASPECTS for k in range(N_CLASSES)]].to_numpy().reshape(-1, 3, N_CLASSES)
    level = p.argmax(-1)
    expect = (p[..., 1:] * np.arange(1, 6)).sum(-1) / np.maximum(p[..., 1:].sum(-1), 1e-6)
    said = level > 0
    year = d["month"].str[:4].astype(int).to_numpy()
    d["n_aspect"] = said.sum(1)
    d["score"] = np.where(said, expect, 0).sum(1) / np.maximum(said.sum(1), 1)
    p_low = p[:, :, 1:3].sum(-1)
    d["complaint"] = (p_low >= CONFIDENT).any(1)
    d["low"] = d["stars"] <= 2
    d["topics"] = [find_topics(s, True) for s in d["norm"]]

    check = validate(d)
    print(json.dumps(check, indent=1, default=float, ensure_ascii=False))
    events = find_events(d)

    months = sorted(d["month"].unique())
    at = {m: i for i, m in enumerate(months)}
    store = json.loads((RAW_DIR / "apps.json").read_text(encoding="utf-8"))
    apps, quotes = {}, {}
    for app, (name, group) in OBSERVATORY_APPS.items():
        idx = np.flatnonzero(d["app"] == app)
        g = d.iloc[idx]
        mi = g["month"].map(at).to_numpy()
        L = len(months)

        def by_month(mask=None, mi=mi):
            return np.bincount(mi if mask is None else mi[mask], minlength=L).tolist()

        lv = level[idx]
        bad = g[g["low"] | g["complaint"]]
        topic_month = {t: np.zeros(L, int) for t in TOPICS}
        for m_, ts in zip(bad["month"].map(at), bad["topics"]):
            for t in ts:
                topic_month[t][m_] += 1
        apps[app] = {
            "name": name, "group": group, "n": len(g), "store": store["apps"][app]["score"],
            "installs": store["apps"][app]["installs"], "stars": np.bincount(g["stars"], minlength=6)[1:].tolist(),
            "month": by_month(), "low": by_month(g["low"].to_numpy()), "sum": np.bincount(mi, g["stars"], L).astype(int).tolist(),
            "aspects": {
                a: {"said": by_month(lv[:, i] > 0), "bad": by_month(lv[:, i] * (lv[:, i] <= 2) > 0),
                    "good": by_month(lv[:, i] >= 4)}
                for i, a in enumerate(ASPECTS)
            },
            # Học bạ: mỗi năm một cặp [điểm trung bình 1-5, số bình luận có nhắc tới], cuối cùng là cả giai đoạn.
            "grade": {a: report_card(expect[idx, i], said[idx, i], year[idx]) for i, a in enumerate(ASPECTS)},
            "bad": by_month((g["low"] | g["complaint"]).to_numpy()),
            "topics": {t: v.tolist() for t, v in topic_month.items()},
        }
        quotes[app] = {}
        picked = [quotable(r, n) and s <= 3 for r, n, s in zip(bad["text"], bad["norm"], bad["stars"])]
        ok = bad[picked].sort_values(
            ["thumbs", "date"], ascending=False).drop_duplicates("norm")
        used = set()
        for t in TOPICS:
            rows = ok[[t in ts and len(ts) <= 2 for ts in ok["topics"]]]
            rows = rows[~rows.index.isin(used)].head(3)
            used |= set(rows.index)
            quotes[app][t] = [[r.text.strip(), int(r.stars), r.month] for r in rows.itertuples()]

    bad = d[d["low"] | d["complaint"]]
    out = {
        "crawled": store["crawled"], "total": len(d), "unique": int(d["text"].nunique()), "months": months,
        "topics": {k: v[0] for k, v in TOPICS.items()}, "apps": apps, "events": events, "validation": check,
        "topicTotal": Counter(t for ts in bad["topics"] for t in ts), "badTotal": len(bad),
    }
    REPORT_DIR.mkdir(exist_ok=True)
    export_topics(apps, out["topicTotal"], len(bad))
    (REPORT_DIR / "observatory.json").write_text(json.dumps(out, ensure_ascii=False, default=float), encoding="utf-8")
    out["quotes"] = quotes

    def trim(x):
        return round(float(x), 4)

    (WEB_DIR / "observatory.js").write_text(
        "globalThis.OBSERVATORY=" + json.dumps(json.loads(json.dumps(out, default=float), parse_float=trim),
                                               ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    for e in events:
        print(OBSERVATORY_APPS[e["app"]][0], e["month"], f"{e['before']:.0%} -> {e['after']:.0%}", f"n={e['n']} z={e['z']:.1f}", e["terms"], e["topics"])
    print("lời chê:", len(bad), dict(out["topicTotal"]))


if __name__ == "__main__":
    main()
