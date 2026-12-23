"""Thu thập bình luận tiếng Việt trên Google Play cho đài quan sát.

python scripts/crawl_reviews.py --limit 500000

Chỉ giữ nội dung, số sao, ngày, phiên bản và lượt hữu ích. Tên, ảnh và mã người dùng bị bỏ ngay
khi nhận về, không ghi ra đĩa.
"""

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, app, reviews

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import OBSERVATORY_APPS, RAW_DIR  # noqa: E402

SINCE = datetime(2019, 1, 1)


def crawl(app_id: str, limit: int) -> pd.DataFrame:
    rows, token, fails = [], None, 0
    while len(rows) < limit:
        try:
            batch, token = reviews(app_id, lang="vi", country="vn", sort=Sort.NEWEST, count=200, continuation_token=token)
            fails = 0
        except Exception as e:
            fails += 1
            if fails > 5:
                print(f"{app_id}: dừng sớm, {e}", flush=True)
                break
            time.sleep(3 * fails)
            continue
        rows += [
            (r["content"], r["score"], r["at"], r["reviewCreatedVersion"], r["thumbsUpCount"], bool(r["replyContent"]))
            for r in batch if r["content"]
        ]
        if not batch or token is None or token.token is None or batch[-1]["at"] < SINCE:
            break
        time.sleep(0.15)
    df = pd.DataFrame(rows, columns=["text", "stars", "date", "version", "thumbs", "replied"])
    df = df[df["date"] >= SINCE].drop_duplicates(["text", "stars", "date"])
    df.insert(0, "app", app_id)
    return df


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--limit", type=int, default=500000, help="Số bình luận tối đa cho mỗi app")
    args = p.parse_args()
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    def job(app_id):
        out = RAW_DIR / f"{app_id}.csv.gz"
        if not out.exists():
            df = crawl(app_id, args.limit)
            df.to_csv(out, index=False)
            print(f"{app_id:45s} {len(df):7,d}  {df.date.min():%Y-%m} đến {df.date.max():%Y-%m}", flush=True)
        info = app(app_id, lang="vi", country="vn")
        return app_id, {k: info[k] for k in ("title", "score", "ratings", "installs", "version")}

    with ThreadPoolExecutor(4) as ex:
        meta = dict(ex.map(job, OBSERVATORY_APPS))
    meta = {"crawled": f"{datetime.now():%Y-%m-%d}", "apps": meta}
    (RAW_DIR / "apps.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
