# Thẻ dữ liệu

## Hai bộ dữ liệu

| | Bộ đã gán nhãn | Bộ đài quan sát |
|---|---|---|
| Số bình luận | 30.000 | 281.882 (160.524 nội dung khác nhau) |
| Ứng dụng | 5 | 20 |
| Thời gian | thu thập đầu 2026 | 01/2019 đến 12/2026 |
| Nhãn | điểm ba khía cạnh | số sao của người viết, điểm do ViSoBERT chấm |
| Có trong repo | có, [`data/`](../data) | chỉ số liệu tổng hợp và trích dẫn ngắn |

Cả hai lấy từ Google Play bằng `google-play-scraper`, ngôn ngữ `vi`, quốc gia `vn`.

## Quyền riêng tư

Tên, ảnh đại diện và mã người viết bị bỏ ngay khi nhận về và không ghi ra đĩa. Trang web chỉ hiện một số câu trích ngắn, đã lọc số điện thoại, liên kết, lời tục và cáo buộc nặng nề. Bộ dữ liệu 282 nghìn câu gốc không được đưa lên GitHub, nhưng ai cũng tạo lại được bằng `scripts/crawl_reviews.py`.

## Chất lượng nhãn

- Nhãn ba khía cạnh do nhóm gán với sự hỗ trợ của LLM, kiểm tra lại theo mẫu.
- Với những câu lặp lại giống hệt nhau, nhãn chỉ trùng với nhãn phổ biến nhất 72% số lần.
- 48% bình luận khen bài học ở mức 5 điểm, trong khi chỉ 8% nhắc tới chi phí. Dữ liệu lệch mạnh về lời khen.

## Giới hạn của bộ đài quan sát

- **Duolingo chỉ có khoảng 13 tháng gần nhất**, vì số bình luận quá lớn nên giới hạn ở 60.000 câu.
- Người viết bình luận không đại diện cho mọi người dùng.
- Google Play có thể đã gỡ bớt bình luận cũ.
- Có những đợt đánh giá thấp theo phong trào. Ví dụ LingoDeer nhận 65 đánh giá 1–2 sao chỉ trong ngày 10/04/2021.
- 60 bình luận quảng cáo cờ bạc, vay tiền đã bị loại.

## Cách nhận diện chủ đề

Mười chủ đề được bắt bằng từ khóa trong [`src/absa/topics.py`](../src/absa/topics.py), rút ra từ các cụm từ xuất hiện nhiều hơn hẳn trong đánh giá 1–2 sao. Một câu được coi là lời chê khi người viết cho 1–2 sao, hoặc khi mô hình chắc từ 75% trở lên rằng có khía cạnh bị chê. Ở ngưỡng này, đọc 60 câu ngẫu nhiên trong nhóm 4–5 sao thì 53 câu đúng là phàn nàn. Phần đọc kiểm tra do trợ lý AI thực hiện, chưa có người thứ hai đối chiếu.

50% lời chê thuộc ít nhất một chủ đề. Phần còn lại thường là câu chê chung như "tệ quá".
