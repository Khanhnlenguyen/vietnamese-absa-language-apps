"""Nén mô hình đã chưng cất và xuất dữ liệu cho docs/.

Tạo ra:
  docs/weights.js   trọng số int8 của mô hình học trò (từ scripts/distill.py)
  docs/stats.js     số liệu cho phần thống kê và so sánh mô hình (cần reports/errors.json từ analyze_errors.py)

Thêm --model-only để chỉ nén trọng số.
"""

import base64
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import APP_NAMES, ASPECT_VI, ASPECTS, N_CLASSES, RAW_DIR, REPORT_DIR, WEB_DIR  # noqa: E402
from absa.data import load_labeled, split_by_text  # noqa: E402
from absa.metrics import evaluate  # noqa: E402
from absa.predict import Predictor  # noqa: E402

STOP = set(
    "là thì mà và của các những một cái này kia để cho nó trong với có tôi mình bạn em mọi người "
    "được bị đã đang sẽ rất quá lắm nên cũng như khi ra vào lại còn nữa thôi nha nhé ạ à ứng dụng "
    "app học tiếng anh emosmile emosad the is a to and i it this for my very so of in you not be nhưng gì mới phải cứ xong hơi cc hết".split()
)


# Âm tiết chỉ có nghĩa khi đi trong cụm ("hữu ích", "đăng nhập"), nên không liệt kê riêng.
FRAGMENT = set("không nhận làm phiên chả ích đăng tự báo đọc đúng thoát tuyệt".split())


def b64(a):
    return base64.b64encode(a.tobytes()).decode()


def export_model():
    """Nén mô hình học trò: mỗi chiều của lớp ẩn dùng int8 với một hệ số riêng."""
    z = np.load(RAW_DIR / "student.npz")
    vocab, idf, emb = z["vocab"].tolist(), z["idf"], z["emb"]
    assert not any("\n" in v for v in vocab)
    scale = np.abs(emb).max(0) / 127
    idf_scale = float(idf.max() / 65535)
    payload = {
        "aspects": ASPECTS, "vocab": "\n".join(vocab),
        "idf": b64(np.round(idf / idf_scale).astype("<u2")), "idfScale": idf_scale,
        "emb": b64(np.round(emb / scale).astype(np.int8)), "embScale": scale.astype(float).round(8).tolist(),
        "bias": z["bias"].astype(float).round(6).tolist(),
        "head": b64(z["head.weight"].astype("<f4")), "headBias": z["head.bias"].astype(float).round(6).tolist(),
    }
    (WEB_DIR / "weights.js").write_text(
        "globalThis.ABSA_WEIGHTS=" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )


def check_model(df):
    """Đo đúng phiên bản đã nén mà web sử dụng, trên tập test chưa từng thấy."""
    _, _, test = split_by_text(df)
    model = Predictor()
    proba = np.stack([model.predict_proba(t) for t in test["X_tho"]])
    return evaluate(test[ASPECTS].values, proba, test["norm"], interval=True), test, proba


def terms(df, aspect, k=9):
    """Từ và cụm hai từ đặc trưng cho nhóm chê (1-2) so với nhóm khen (4-5)."""
    def count(d):
        c = Counter()
        for s in d["norm"]:
            w = s.split()
            grams = {t for t in w if t not in STOP and t not in FRAGMENT and len(t) > 1}
            grams |= {f"{a} {b}" for a, b in zip(w, w[1:]) if a not in STOP and b not in STOP and b != "quảng"}
            c.update(grams)
        return c

    def widen(t, d):
        """Thay từ đơn bằng cụm hai từ nếu nó hầu như luôn đi trong cụm đó (vời -> tuyệt vời)."""
        if " " in t:
            return t
        pairs = Counter()
        total = 0
        for s in d["norm"]:
            w = s.split()
            total += t in w
            pairs.update({f"{a} {b}" for a, b in zip(w, w[1:]) if t in (a, b)})
        if not pairs:
            return t
        best, n = pairs.most_common(1)[0]
        return best if n >= 0.6 * total else t

    neg_d, pos_d = df[df[aspect].between(1, 2)], df[df[aspect] >= 4]
    neg, pos = count(neg_d), count(pos_d)
    out = {}
    for name, a, b, na, nb in (("neg", neg, pos, len(neg_d), len(pos_d)), ("pos", pos, neg, len(pos_d), len(neg_d))):
        floor = max(7, 0.012 * na)
        score = {t: math.log((c + 1) / (na + 2)) - math.log((b[t] + 1) / (nb + 2)) for t, c in a.items() if c >= floor}
        ranked = sorted((t for t in score if score[t] > 0.6), key=lambda t: -score[t] * math.sqrt(a[t]))
        keep = []
        side = neg_d if name == "neg" else pos_d
        for t in ranked:
            t = widen(t, side)
            if not any(set(t.split()) & set(u.split()) for u in keep):
                keep.append(t)
            if len(keep) == k:
                break
        hits = {t: int(side["norm"].map(lambda s, t=t: f" {t} " in f" {s} ").sum()) for t in keep}
        out[name] = sorted(([t, n, round(n / na, 4)] for t, n in hits.items()), key=lambda r: -r[1])
    return out


def main():
    df = load_labeled()
    if (RAW_DIR / "student.npz").exists():
        export_model()
    else:
        print("Không có data/raw/student.npz, giữ nguyên docs/weights.js")
    if "--model-only" in sys.argv:
        return
    web_eval, test, proba = check_model(df)
    counts = {
        app: {a: np.bincount(d[a], minlength=N_CLASSES).tolist() for a in ASPECTS}
        for app, d in df.groupby("App")
    }
    runs = {}
    for f in sorted((REPORT_DIR / "runs").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        runs[r["name"]] = {
            "overall": r["test"]["overall"], "aspects": r["test"]["aspects"], "ci95": r["test"]["ci95"],
            "seconds": r.get("seconds"), "params": r.get("params"),
        }
    # Trang web chạy bản đã nén int8, nên bảng so sánh dùng số đo của chính bản đó.
    runs["Student"].update({k: web_eval[k] for k in ("overall", "aspects", "ci95")})
    stats = {
        "apps": APP_NAMES, "aspectVi": ASPECT_VI, "counts": counts, "total": len(df),
        "terms": {a: terms(df, a) for a in ASPECTS},
        "audit": json.loads((REPORT_DIR / "audit.json").read_text(encoding="utf-8")),
        "runs": runs, "web": web_eval, "nTest": len(test), "nTexts": test["norm"].nunique(),
        "errors": json.loads((REPORT_DIR / "errors.json").read_text(encoding="utf-8")),
    }
    (WEB_DIR / "stats.js").write_text(
        "globalThis.ABSA_STATS=" + json.dumps(stats, ensure_ascii=False, separators=(",", ":"), default=float) + ";\n",
        encoding="utf-8",
    )
    (REPORT_DIR / "web_model.json").write_text(json.dumps(web_eval, indent=1, default=float))
    # Mẫu đối chiếu cho kiểm thử Python và JavaScript
    pick = test.sample(60, random_state=7).index
    parity = [{"text": test.X_tho[i], "proba": proba[i].round(4).tolist()} for i in pick]
    fixtures = Path(__file__).resolve().parents[1] / "tests" / "fixtures"
    fixtures.mkdir(exist_ok=True)
    (fixtures / "parity.json").write_text(json.dumps(parity, ensure_ascii=False, indent=0), encoding="utf-8")
    print(json.dumps(web_eval["overall"], indent=1))
    for a in ASPECTS:
        print(a, stats["terms"][a])


if __name__ == "__main__":
    main()
