"""Nhận diện chủ đề phàn nàn bằng luật từ khóa trên văn bản đã chuẩn hóa.

Danh sách được rút ra từ các cụm 2-3 từ xuất hiện nhiều hơn hẳn trong bình luận 1-2 sao. Dùng luật
thay vì mô hình để ai cũng kiểm tra và sửa được; một bình luận có thể thuộc nhiều chủ đề.
"""

from __future__ import annotations

import re

from .text import normalize

# Người đã trả tiền rồi mới gặp lỗi thì không phải đang chê giá.
_NOT_PAID = r"(?<!đã )(?<!khi )(?<!mình )(?<!tôi )(?<!tui )(?<!em )(?<!vừa )(?<!lỡ )"
_PLAN = r"(?:gói|bản|vip|pro|premium|super|plus|max|khóa|khoá)"

TOPICS: dict[str, tuple[str, str]] = {
    "ads": ("Quảng cáo", r"(?<!như )(?<!đã )quảng cáo(?! (?:là |thì |app |nói )*miễn phí)|ads"),
    "price": (
        "Phải trả tiền",
        _NOT_PAID + r"(?<!không cần )(?<!không phải )(?:đóng|nạp|trả|tốn|thu|mất|nộp|tính|đòi|cần) (?:thêm |nhiều |quá nhiều )?(?:tiền|phí)(?! oan)"
        r"|(?:không|có|làm gì có) tiền|có phí|" + _NOT_PAID + r"mua " + _PLAN
        + r"|(?:bắt|ép|đòi|phải|cần|mới|kêu|mời|dụ|toàn) (?:\S+ ){0,3}(?:mua|nạp|đóng tiền|trả phí|đăng ký gói|đăng kí gói|nâng cấp|vip|pro|premium|super|plus)"
        r"|(?:quá|hơi|rất|khá) (?:đắt|mắc|cao)|(?:đắt|mắc) quá|giá (?:cao|đắt|mắc|quá)",
    ),
    "billing": (
        "Trừ tiền, hoàn tiền",
        r"trừ (?:\S+ ){0,2}tiền|tiền (?:\S+ ){0,3}bị trừ|trừ (?:phí|thẳng|vào thẻ|\d{3,}|\d+ ?(?:k|tr|triệu|nghìn|ngàn|đồng))|(?:tự|tự động|tự ý|tự nhiên) (?:trừ|gia hạn|thanh toán|mất \d)"
        r"|mất (?:tiền )?oan|hoàn (?:lại |trả )?(?:lại )?(?:tiền|phí)|hoàn trả|gia hạn (?:tự động|mà|khi|không)"
        r"|(?:hủy|huỷ|hủy bỏ|dừng) (?:\S+ )?(?:gói|đăng ký|đăng kí|gia hạn|thanh toán)|lừa tiền|(?:lừa đảo|scam)(?: \S+){0,12} (?:tiền|\d{3,}|\d+ ?(?:k|tr|triệu))|(?:tiền|\d{3,}|\d+ ?(?:k|tr|triệu))(?: \S+){0,12} (?:lừa đảo|scam)",
    ),
    "limit": (
        "Giới hạn lượt học",
        r"năng lượng|energy|(?<!đau )(?<!trúng )(?<!đứng )tim(?! mạch)|(?:hết|cục|thanh|nạp|sạc|bằng|cái|mất) pin"
        r"|hết (?:mạng|lượt|máu)|(?<!không )(?<!vô )giới hạn|(?:số|mấy|thêm|\d) lượt",
    ),
    "bug": (
        "Lỗi, văng, lag",
        r"(?<!bắt )(?<!sửa )lỗi(?! sai| chính tả| ngữ pháp| phát âm)|sửa lỗi(?! sai| chính tả| ngữ pháp| phát âm)|văng|lag|giật|đơ|đứng máy|bug|treo(?: máy)?|(?:tự|tự động|bị|cứ|hay) (?:thoát|out)|thoát ra(?: ngoài)? (?:hoài|liên tục|luôn|suốt)"
        r"|không (?:mở|vào|tải|load|kết nối|chạy|sử dụng|dùng|xem) (?:\S+ )?được|không nghe (?:thấy|được) (?:gì|âm thanh|tiếng|từ|audio)|không vào|vào không được|(?:mất|không có) (?:tiếng|âm thanh)(?! việt| anh| nhật| trung| hàn| pháp| đức)"
        r"|màn hình (?:đen|trắng)|(?:load|tải|loading) (?:\S+ ){0,2}(?:mãi|lâu|chậm|hoài)|(?:quá|rất) (?:chậm|lâu)|xoay vòng|quay vòng",
    ),
    "account": (
        "Tài khoản, mất tiến độ",
        r"đăng (?:nhập|xuất)|mật khẩu|otp|mã xác (?:nhận|thực)|(?:mất|khóa|khoá|tạo|xóa|xoá|khôi phục|lấy lại|đổi|liên kết|kích hoạt|chuyển) (?:\S+ ){0,2}(?:tài khoản|nick|acc)"
        r"|(?:tài khoản|nick|acc) (?:\S+ ){0,3}(?:mất|bị khóa|bị khoá|hết hạn|không vào|không tồn tại)"
        r"|mất (?:\S+ ){0,3}(?:chuỗi|streak|dữ liệu|tiến độ|tiến trình|lộ trình|học phần)|khôi phục (?:\S+ ){0,2}(?:tài khoản|chuỗi|streak|dữ liệu|mật khẩu|tiến độ)",
    ),
    "speech": (
        "Nhận giọng nói",
        r"nhận (?:diện|dạng|biết|được)(?! (?:\S+ )?(?:chữ|mặt|hình|khuôn|quà))(?: \S+){0,3} (?:giọng|âm|tiếng|nói|phát)|(?:giọng nói|âm thanh) (?:\S+ ){0,3}nhận"
        r"|micro?|ghi âm|thu âm|(?:đọc|nói|phát âm) (?:\S+ ){0,2}(?:đúng|chuẩn|rõ|to)(?: \S+){0,8} (?:sai|không|chưa|vẫn|bảo|báo|chấm)|(?:đọc|nói|phát âm) sai(?: \S+){0,6} (?:đúng|điểm)",
    ),
    "update": (
        "Bản cập nhật",
        r"(?<!không )(?<!chưa )cập nhật(?! (?:streak|chuỗi|điểm|kn))|update|phiên bản (?!mới nhất)|(?:lên|ở) phiên bản|bản (?:mới(?! nhất)|cũ|trước)|giao diện (?:mới|cũ)|(?:trả|quay|trở|đổi|làm) (?:lại |về )+(?:như |hệ thống |giao diện |cơ chế |cái )?(?:cũ|trước|xưa|tim|trái tim|5 tim)",
    ),
    "support": (
        "Chăm sóc khách hàng",
        r"chăm sóc|cskh|tư vấn|gọi (?:điện|hoài|liên tục|suốt|làm phiền|nhiều|cả ngày|mỗi ngày)|(?:gọi|nhắn|nhân viên) (?:\S+ ){0,4}làm phiền|hotline|nhân viên|tổng đài|telesale"
        r"|support|(?<!app )(?<!nó )gửi (?:mail|email|gmail)(?: \S+){0,6} (?:hỗ trợ|phản hồi|giải quyết|trả lời|không ai|mãi)|liên hệ|không liên lạc|liên lạc (?:với|hỗ trợ|không)|(?<!app )(?<!ứng dụng )không (?:thấy |ai |được |có |thèm |bao giờ )?(?:phản hồi|trả lời(?! sai| đúng| được| câu)|hồi âm)|không (?:được |ai )?hỗ trợ(?! tiếng| máy| cho| trên| sử dụng| ngôn ngữ)",
    ),
    "notify": (
        "Nhắc học quá nhiều",
        r"(?:gửi|nhắn|spam|hiện|nhảy) (?:\S+ ){0,3}(?:thông báo|tin nhắn|mail|email|gmail|thư)(?! lỗi)|(?<!không )(?<!chưa )(?<!có )thông báo (?:\S+ ){0,3}(?:nhiều|hoài|suốt|liên tục|phiền|mãi|cả ngày)"
        r"|nhắc (?:nhở |tôi |mình )?(?:học )?(?:hoài|suốt|nhiều|liên tục|mãi)|(?:tắt|xóa|xoá|gỡ) (?:\S+ ){0,6}(?:vẫn|mà) (?:\S+ ){0,4}(?:thông báo|gửi|nhắn)|khủng bố|spam|dọa|đe doạ",
    ),
    "content": (
        "Nội dung, chấm sai",
        r"dịch (?:\S+ )?sai|sai (?:nghĩa|đáp án|kiến thức|chính tả)|sát nghĩa|đáp án|không (?:có |được )?giải thích(?: \S+)?"
        r"|(?:trả lời|làm|viết|ghi|chọn|dịch|điền|câu) (?:\S+ )?đúng(?: \S+){0,7} sai|chấm sai|lặp (?:đi lặp )?lại(?! lỗi)|nhàm(?: chán)?|dạy (?:\S+ ){0,2}(?:sai|dở|chán)"
        r"|(?:khó|không) hiểu (?:bài|nghĩa|nội dung|câu|từ|gì (?:cả|hết|luôn))|ít bài|(?:thiếu|không có|không dạy|phần) ngữ pháp|không có (?:tiếng việt|phiên âm|bản dịch|nghĩa)"
        r"|(?:bài|học|nội dung|kiến thức) (?:\S+ ){0,3}(?:quá|hơi) (?:dễ|khó|ít)|nội dung (?:\S+ ){0,2}(?:chán|nghèo|sơ sài|ít|không hay)",
    ),
}
_RULES = {k: re.compile(rf"(?<!\S)(?:{pattern})(?!\S)") for k, (_, pattern) in TOPICS.items()}


def find_topics(text: str, normalized: bool = False) -> list[str]:
    s = text if normalized else normalize(text)
    return [k for k, rule in _RULES.items() if rule.search(s)]
