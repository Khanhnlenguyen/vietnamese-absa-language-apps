# Thẻ mô hình

## Tóm tắt

| | |
|---|---|
| Nhiệm vụ | Cho điểm 1–5 hoặc "không nhắc tới" với ba khía cạnh: bài học, ứng dụng, chi phí |
| Ngôn ngữ | Tiếng Việt, gồm teencode, emoji và chữ không dấu ở mức vừa phải |
| Kiến trúc | TF-IDF cụm 1–3 từ và 2–4 ký tự (20.000 đặc trưng), một lớp ẩn 24 nút ReLU, ba đầu ra softmax 6 lớp |
| Kích thước | 0,9 MB (int8), khoảng 0,57 MB khi trình duyệt tải về |
| Tệp | [`docs/weights.js`](../docs/weights.js), dùng chung cho web và Python |

## Cách huấn luyện

1. ViSoBERT được fine-tune trên 20.342 bình luận đã gán nhãn.
2. ViSoBERT chấm 143.019 nội dung mới từ đài quan sát, giữ lại toàn bộ xác suất làm nhãn mềm.
3. Mô hình nhỏ học từ cả hai nguồn. Mọi nội dung thuộc tập validation và test đều bị loại khỏi bước 2 và 3.

Cấu hình được chọn theo tập validation, không theo tập test. Kết quả từng cấu hình nằm trong [`distill.json`](distill.json).

## Kết quả

| Mô hình | F1, 3 mức | Đúng 3 mức | Đúng 5 mức | Lệch tối đa 1 điểm |
|---|:-:|:-:|:-:|:-:|
| **Bản chưng cất (chạy trên web)** | **72,6** (71,1–74,0) | **81,2** | **64,4** (63,0–65,7) | **90,3** |
| ViSoBERT | 71,8 (70,3–73,1) | 79,6 | 63,2 (61,8–64,5) | 89,9 |
| Logistic Regression | 70,5 (69,1–71,8) | 79,1 | 61,6 (60,3–62,9) | 89,2 |
| *Luôn đoán lớp đông nhất* | 43,0 (42,0–44,1) | 72,2 | 47,5 (46,1–48,9) | 72,6 |

Đo trên 5.658 bình luận với 3.731 nội dung chưa từng xuất hiện khi huấn luyện, mỗi nội dung tính một lần.

| Khía cạnh | F1 phát hiện có nhắc tới | F1, 3 mức | Đúng 5 mức | Số câu có nhắc tới |
|---|:-:|:-:|:-:|--:|
| Bài học | 93,2 | 69,3 | 69,1 | 5.204 |
| Ứng dụng | 86,0 | 70,3 | 58,3 | 4.804 |
| Chi phí | 82,8 | 56,7 | 70,0 | 468 |

**Kiểm chứng độc lập với số sao.** Trên 129.060 bình luận mới, điểm mô hình phân biệt đánh giá 4–5 sao với 1–2 sao có AUC 0,944. Số sao không được dùng khi huấn luyện. Phép đo này dùng điểm của ViSoBERT, là mô hình đã chấm dữ liệu đài quan sát.

## Nên và không nên dùng

Phù hợp để tổng hợp xu hướng trên nhiều bình luận, tìm nhanh lời chê, và học tập.

Không phù hợp để quyết định dựa trên một bình luận riêng lẻ, đánh giá con người, hoặc áp dụng cho lĩnh vực khác mà không kiểm tra lại.

## Điểm yếu đã biết

- Hay nhầm điểm 4 với 5, vì chính nhãn dữ liệu cũng không nhất quán ở ranh giới này.
- Nhầm với câu đùa, lời khen nói ngược ("không có app này chắc rớt") và câu không liên quan tới app.
- Ít gặp lời khen về chi phí khi học (237 mẫu), nên phần này kém tin cậy nhất.
- Khi bình luận không nhắc rõ khía cạnh nào, mô hình thường vẫn chấm phần ứng dụng.
