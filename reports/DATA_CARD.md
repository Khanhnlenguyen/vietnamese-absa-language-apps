# Thẻ dữ liệu

## Hai bộ dữ liệu

| | Bộ đã gán nhãn | Bộ đài quan sát |
|---|---|---|
| Số bình luận | 30.000 | 622.691 (374.835 nội dung khác nhau) |
| Ứng dụng | 5 | 20 |
| Thời gian | thu thập đầu 2026 | 01/2019 đến 12/2026 |
| Nhãn | điểm ba khía cạnh | số sao của người viết, điểm do ViSoBERT chấm |
| Có trong repo | có, [`data/`](../data) | chỉ số liệu tổng hợp và trích dẫn ngắn |

Cả hai lấy từ Google Play bằng `google-play-scraper`, ngôn ngữ `vi`, quốc gia `vn`.

## Quyền riêng tư

Tên, ảnh đại diện và mã người viết bị bỏ ngay khi nhận về và không ghi ra đĩa. Trang web chỉ hiện một số câu trích ngắn, đã lọc số điện thoại, liên kết, lời tục và cáo buộc nặng nề. Các câu gốc không được đưa lên GitHub, nhưng ai cũng tạo lại được bằng `scripts/crawl_reviews.py`.

Trang đố vui dùng 244 câu bốc ngẫu nhiên, mỗi mức sao một lượng gần bằng nhau, không câu nào nằm trong dữ liệu đã gán nhãn. Trợ lý AI đã đọc 300 câu ứng viên và bỏ 56 câu tục, vô nghĩa, lộ sẵn số sao hoặc có số sao trái hẳn nội dung. Danh sách bỏ nằm trong `scripts/quiz_skip.txt`.

## Chất lượng nhãn

- Nhãn ba khía cạnh do nhóm gán với sự hỗ trợ của LLM, kiểm tra lại theo mẫu.
- Với những câu lặp lại giống hệt nhau, nhãn chỉ trùng với nhãn phổ biến nhất 72% số lần.
- 48% bình luận khen bài học ở mức 5 điểm, trong khi chỉ 8% nhắc tới chi phí. Dữ liệu lệch mạnh về lời khen.

## Giới hạn của bộ đài quan sát

- **Duolingo chiếm 64% số bình luận.** Vì vậy các so sánh giữa app dùng tỷ lệ trong từng app, còn con số gộp nghiêng về Duolingo.
- Người viết bình luận không đại diện cho mọi người dùng.
- Google Play có thể đã gỡ bớt bình luận cũ.
- Có những đợt đánh giá thấp theo phong trào. Ví dụ LingoDeer nhận 65 đánh giá 1–2 sao chỉ trong ngày 10/04/2021.
- 115 bình luận quảng cáo cờ bạc, vay tiền đã bị loại.

## Cách nhận diện chủ đề

Mười một chủ đề được bắt bằng từ khóa trong [`src/absa/topics.py`](../src/absa/topics.py), rút ra từ các cụm từ xuất hiện nhiều hơn hẳn trong đánh giá 1–2 sao. Một câu được coi là lời chê khi người viết cho 1–2 sao, hoặc khi mô hình chắc từ 75% trở lên rằng có khía cạnh bị chê. Ở ngưỡng này, đọc 80 câu ngẫu nhiên trong nhóm 4–5 sao thì 68 câu đúng là phàn nàn. Phần đọc kiểm tra do trợ lý AI thực hiện, chưa có người thứ hai đối chiếu.

### Bộ luật đúng đến đâu

Đọc ngẫu nhiên 15 câu cho mỗi chủ đề, lấy từ dữ liệu cuối và không trùng câu đã dùng khi sửa luật. 147 trong 165 câu (89%) đúng là nói về chủ đề được gắn. Bộ luật đầu tiên chỉ đạt khoảng 78%.

| Chủ đề | Đúng trên 15 câu |
|---|:-:|
| Quảng cáo | 14 |
| Phải trả tiền | 14 |
| Trừ tiền, hoàn tiền | 14 |
| Giới hạn lượt học | 14 |
| Lỗi, văng, lag | 13 |
| Tài khoản, mất tiến độ | 11 |
| Nhận giọng nói | 15 |
| Bản cập nhật | 13 |
| Chăm sóc khách hàng | 11 |
| Nhắc học quá nhiều | 13 |
| Nội dung, chấm sai | 15 |

45% lời chê thuộc ít nhất một chủ đề. Phần còn lại gồm câu chê chung như "tệ quá" và những chuyện luật chưa bắt được, ví dụ xếp hạng hay môn cờ vua.
