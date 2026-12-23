"""Nhận diện chủ đề phàn nàn bằng luật từ khóa trên văn bản đã chuẩn hóa.

Danh sách được rút ra từ các cụm 2-3 từ xuất hiện nhiều hơn hẳn trong bình luận 1-2 sao. Dùng luật
thay vì mô hình để ai cũng kiểm tra và sửa được; một bình luận có thể thuộc nhiều chủ đề.
"""

from __future__ import annotations

import re

from .text import normalize

TOPICS: dict[str, tuple[str, str]] = {
    "ads": ("Quảng cáo", r"quảng cáo|ads"),
    "price": (
        "Phải trả tiền",
        r"(?:đóng|nạp|trả|tốn|thu|mất|nộp|bỏ|bắt|cần|có) (?:tiền|phí)|tính phí|có phí|mua (?:gói|bản|vip|pro|premium|super)"
        r"|bắt (?:mua|nạp|đóng|trả)|phải mua|quá đắt|đắt quá|mắc quá|giá cao|premium|vip|bản pro|gói pro|gói super",
    ),
    "billing": (
        "Trừ tiền, hoàn tiền",
        r"trừ (?:tiền|mất|luôn|của|\d+)|bị trừ|tự (?:động )?trừ|hoàn (?:lại )?tiền|hoàn trả|tự (?:động )?gia hạn|lừa đảo|lừa tiền"
        r"|lừa người|mất tiền|(?:hủy|huỷ) (?:gói|đăng ký|đăng kí|gia hạn)|scam",
    ),
    "limit": (
        "Giới hạn lượt học",
        r"năng lượng|tim|hết (?:tim|mạng|lượt|pin|máu)|(?:trái|mất|thêm|\d) tim|giới hạn|(?:chờ|đợi) (?:\d+|mấy|cả|tới|đến|hồi|24|lâu)",
    ),
    "bug": (
        "Lỗi, văng, lag",
        r"lỗi|văng|lag|giật|đơ|bug|treo máy|bị treo|tự thoát|thoát ra|không (?:mở|vào|tải|load|đăng kí|đăng ký) được|không vào|vào không được|bị mất tiếng|màn hình đen|load (?:mãi|lâu)|xoay vòng",
    ),
    "account": (
        "Tài khoản, mất tiến độ",
        r"đăng (?:nhập|xuất)|tài khoản|mật khẩu|mã otp|mất (?:hết |toàn bộ )?(?:chuỗi|streak|dữ liệu|tiến độ|lộ trình|học phần)|khôi phục|học lại từ đầu",
    ),
    "speech": (
        "Nhận giọng nói",
        r"nhận (?:diện|dạng|được giọng|giọng)|micro?|ghi âm|thu âm|(?:đọc|nói|phát âm) (?:đúng|chuẩn|sai|rõ)|giọng nói",
    ),
    "update": (
        "Bản cập nhật",
        r"cập nhật|bản (?:mới|cũ)|phiên bản|update|giao diện (?:mới|cũ)|càng ngày càng|ngày càng",
    ),
    "support": (
        "Chăm sóc khách hàng",
        r"khách hàng|cskh|tư vấn|gọi điện|làm phiền|hotline|nhân viên|tổng đài|liên hệ|không (?:phản hồi|trả lời|hỗ trợ)",
    ),
    "content": (
        "Nội dung bài học",
        r"dịch sai|sai nghĩa|đáp án|không giải thích|giải thích|lặp (?:đi )?lại|nhàm(?: chán)?|khó hiểu|ít bài|ngữ pháp"
        r"|không có tiếng việt|không hiểu|quá (?:dễ|khó)",
    ),
}
_RULES = {k: re.compile(rf"(?<!\S)(?:{pattern})(?!\S)") for k, (_, pattern) in TOPICS.items()}


def find_topics(text: str, normalized: bool = False) -> list[str]:
    s = text if normalized else normalize(text)
    return [k for k, rule in _RULES.items() if rule.search(s)]
