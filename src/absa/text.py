"""Chuẩn hóa văn bản và sinh đặc trưng.

Logic ở đây được viết lại y hệt trong ``docs/model.js`` để web dự đoán giống Python.
Khi sửa một bên phải sửa bên còn lại; ``tests/test_web_parity.py`` sẽ báo nếu lệch.
"""

from __future__ import annotations

import re
import unicodedata

# Chỉ gồm những viết tắt gần như không gây nhập nhằng. Khác với bản đầu, "hay" được giữ
# lại vì trong đánh giá ứng dụng nó hầu như luôn có nghĩa là "thú vị, tốt".
TEENCODE = {
    "ko": "không", "k": "không", "kh": "không", "kg": "không", "hok": "không",
    "hông": "không", "hem": "không", "khong": "không", "kông": "không",
    "đc": "được", "dc": "được", "đk": "được", "duoc": "được",
    "bik": "biết", "biet": "biết", "bít": "biết",
    "lm": "làm", "lam": "làm", "ns": "nói",
    "mik": "mình", "mk": "mình", "mih": "mình",
    "bn": "bạn", "mn": "mọi người", "mng": "mọi người",
    "thik": "thích", "thjk": "thích", "iu": "yêu",
    "rat": "rất", "rât": "rất", "rấc": "rất",
    "oke": "ok", "oki": "ok", "okie": "ok", "okey": "ok", "okay": "ok",
    "vs": "với", "lun": "luôn", "luon": "luôn", "qá": "quá", "qa": "quá", "wa": "quá",
    "bt": "bình thường", "bth": "bình thường", "tv": "tiếng việt",
    "ứg": "ứng", "ud": "ứng dụng", "ưd": "ứng dụng", "apps": "app",
    "qc": "quảng cáo", "tks": "cảm ơn", "thanks": "cảm ơn", "nta": "người ta",
    "hoc": "học", "tot": "tốt",
}

EMOJI = "\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50"
_SMILE = re.compile(r"[:=]-?\)+")
_SAD = re.compile(r"[:=]-?\(+")
_ELONGATED = re.compile(r"([^\W\d_])\1{2,}")
_TOKEN = re.compile(rf"[^\W_]+|[{EMOJI}]")


def tokenize(text: object) -> list[str]:
    """Tách bình luận thành danh sách token đã chuẩn hóa."""
    s = unicodedata.normalize("NFC", str(text)).lower()
    s = _SMILE.sub(" emosmile ", s)
    s = _SAD.sub(" emosad ", s)
    s = _ELONGATED.sub(r"\1", s)
    out: list[str] = []
    for tok in _TOKEN.findall(s):
        out.extend(TEENCODE.get(tok, tok).split(" "))
    return out


def normalize(text: object) -> str:
    return " ".join(tokenize(text))


def strip_accents(text: object) -> str:
    """Bỏ dấu như khi người dùng gõ nhanh trên điện thoại: "đắt quá" thành "dat qua"."""
    s = unicodedata.normalize("NFD", str(text).replace("đ", "d").replace("Đ", "D"))
    return unicodedata.normalize("NFC", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def features(text: object) -> list[str]:
    """Đặc trưng n-gram: từ (1-3) có tiền tố ``w:`` và ký tự (2-4) có tiền tố ``c:``."""
    return features_from_tokens(tokenize(text))


def features_from_tokens(toks: list[str]) -> list[str]:
    out: list[str] = []
    for n in (1, 2, 3):
        out.extend("w:" + " ".join(toks[i : i + n]) for i in range(len(toks) - n + 1))
    for tok in toks:
        padded = f"_{tok}_"
        for n in (2, 3, 4):
            out.extend("c:" + padded[i : i + n] for i in range(len(padded) - n + 1))
    return out
