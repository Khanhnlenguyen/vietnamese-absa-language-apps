import json
import re
from pathlib import Path

import pytest

from absa.config import OBSERVATORY_APPS, WEB_DIR
from absa.topics import TOPICS, find_topics


@pytest.mark.parametrize(
    ("text", "topic"),
    [
        ("Quảng cáo nhiều quá", "ads"),
        ("chưa gì đã bắt nạp tiền", "price"),
        ("tự động trừ tiền mà ko báo", "billing"),
        ("hết năng lượng là ko học đc nữa", "limit"),
        ("app lag, văng liên tục", "bug"),
        ("ko đăng nhập đc", "account"),
        ("đọc đúng mà cứ báo sai", "speech"),
        ("cập nhật xong tệ hơn bản cũ", "update"),
        ("nhân viên gọi điện suốt ngày", "support"),
        ("dịch sai nghĩa nhiều", "content"),
        ("trả lời đúng mà báo sai", "content"),
        ("xóa app rồi mà vẫn gửi thông báo", "notify"),
    ],
)
def test_finds_topic(text, topic):
    assert topic in find_topics(text)


def test_praise_has_no_topic():
    assert find_topics("app rất hay, học vui lắm") == []


def test_keyword_must_be_a_whole_word():
    assert "bug" not in find_topics("lagoon đẹp")


@pytest.mark.parametrize(
    ("text", "topic"),
    [
        ("không hiểu sao không vào được", "content"),
        ("ứng dụng hay nhưng mất tiền mới học được", "billing"),
        ("đã mua gói premium mà không vào học được", "price"),
        ("đọc sách vui, không cần trả tiền", "price"),
        ("càng ngày càng tệ", "update"),
        ("quảng cáo làm phiền", "support"),
    ],
)
def test_known_false_alarms_stay_out(text, topic):
    assert topic not in find_topics(text)


@pytest.fixture(scope="module")
def observatory():
    raw = (WEB_DIR / "observatory.js").read_text(encoding="utf-8")
    return json.loads(raw.split("=", 1)[1].rstrip().rstrip(";"))


def test_observatory_totals_add_up(observatory):
    o = observatory
    assert set(o["apps"]) == set(OBSERVATORY_APPS)
    assert set(o["topics"]) == set(TOPICS)
    assert sum(a["n"] for a in o["apps"].values()) == o["total"]
    for a in o["apps"].values():
        assert sum(a["month"]) == sum(a["stars"]) == a["n"]
        assert sum(a["low"]) == a["stars"][0] + a["stars"][1]
        assert len(a["month"]) == len(o["months"])
        assert all(b <= n for b, n in zip(a["low"], a["month"]))


def test_public_files_carry_no_user_identity(observatory):
    text = (Path(WEB_DIR) / "observatory.js").read_text(encoding="utf-8")
    assert "userName" not in text and "reviewId" not in text
    for app in observatory["quotes"].values():
        for rows in app.values():
            assert all(len(r) == 3 for r in rows)


def test_quotes_are_clean(observatory):
    blocked = re.compile(r"(?<!\w)(?:đm|vcl|vch|qq|đéo|cức|aqq|căc|cặc|lồn|shit\w*|fuck\w*|del|tạo lao|quần què|lừa đảo|trung quốc)(?!\w)")
    quotes = [r[0] for app in observatory["quotes"].values() for rows in app.values() for r in rows]
    assert quotes
    assert not [q for q in quotes if blocked.search(q.lower()) or re.search(r"\d{9,}|https?:|@", q)]
